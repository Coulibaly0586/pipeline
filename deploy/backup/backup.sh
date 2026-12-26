#!/bin/sh
# =================================================================
#  Sauvegardes PostgreSQL de Pipeline (service « backup » de la production)
#
#    backup.sh schedule        boucle : une sauvegarde par jour à BACKUP_AT (UTC)
#    backup.sh once            une sauvegarde tout de suite, puis rotation
#    backup.sh health          code 0 si la dernière sauvegarde a moins de 26 h
#    backup.sh restore FICHIER restaure un fichier .dump dans la base (ÉCRASE les données)
#
#  Variables : PGHOST, PGUSER, PGPASSWORD, PGDATABASE (connexion, lues par pg_dump)
#    BACKUP_DIR (/backups)  BACKUP_AT (03:00)  KEEP_DAILY (7)  KEEP_WEEKLY (4)
#    METRICS_DIR : si défini, y écrit backup.prom pour Prometheus (node-exporter)
#
#  Exécuté dans l'image postgres:18-alpine : sh de busybox, pg_dump de la même
#  version majeure que le serveur.
# =================================================================
set -eu

BACKUP_DIR="${BACKUP_DIR:-/backups}"
BACKUP_AT="${BACKUP_AT:-03:00}"
KEEP_DAILY="${KEEP_DAILY:-7}"
KEEP_WEEKLY="${KEEP_WEEKLY:-4}"
METRICS_DIR="${METRICS_DIR:-}"
DAILY="$BACKUP_DIR/quotidiennes"
WEEKLY="$BACKUP_DIR/hebdomadaires"
STAMP="$BACKUP_DIR/.derniere-reussite"

log() { echo "$(date -u +%Y-%m-%dT%H:%M:%SZ) backup: $*"; }

# Métriques au format texte de Prometheus, écrites d'un coup (fichier temporaire puis mv)
write_metrics() {
  [ -n "$METRICS_DIR" ] || return 0
  mkdir -p "$METRICS_DIR"
  tmp="$METRICS_DIR/.backup.prom.$$"
  {
    echo "# HELP pipeline_backup_last_success_timestamp_seconds Fin de la dernière sauvegarde réussie (horodatage Unix)."
    echo "# TYPE pipeline_backup_last_success_timestamp_seconds gauge"
    echo "pipeline_backup_last_success_timestamp_seconds $1"
    echo "# HELP pipeline_backup_last_size_bytes Taille de la dernière sauvegarde."
    echo "# TYPE pipeline_backup_last_size_bytes gauge"
    echo "pipeline_backup_last_size_bytes $2"
  } > "$tmp"
  mv "$tmp" "$METRICS_DIR/backup.prom"
}

# Garde les N fichiers les plus récents d'un dossier (noms horodatés : l'ordre alphabétique suffit)
keep_newest() {
  dir="$1" keep="$2"
  ls -1 "$dir"/*.dump 2>/dev/null | sort -r | tail -n +"$((keep + 1))" | while read -r old; do
    log "rotation : suppression de $(basename "$old")"
    rm -f "$old"
  done
}

# Chaque étape est vérifiée à la main : dans « backup_once || … », le shell
# désactive set -e à l'intérieur de la fonction.
backup_once() {
  mkdir -p "$DAILY" "$WEEKLY" || return 1
  name="pipeline-$(date -u +%Y-%m-%d_%H%M).dump"
  tmp="$DAILY/.$name.partiel"
  log "début : $PGDATABASE vers $name"
  # Format custom : compressé, restauration sélective possible avec pg_restore.
  # Un fichier illisible ne doit jamais remplacer une bonne sauvegarde.
  if ! pg_dump --format=custom --no-owner --file="$tmp" || ! pg_restore --list "$tmp" > /dev/null; then
    rm -f "$tmp"
    log "ÉCHEC : sauvegarde abandonnée, les précédentes sont intactes"
    return 1
  fi
  mv "$tmp" "$DAILY/$name" || return 1
  # Le dimanche, une copie est gardée plus longtemps
  if [ "$(date -u +%u)" = "7" ]; then
    cp "$DAILY/$name" "$WEEKLY/$name" || return 1
  fi
  keep_newest "$DAILY" "$KEEP_DAILY"
  keep_newest "$WEEKLY" "$KEEP_WEEKLY"
  size=$(wc -c < "$DAILY/$name" | tr -d ' ')
  now=$(date -u +%s)
  echo "$now" > "$STAMP" || return 1
  write_metrics "$now" "$size"
  log "terminée : $name ($size octets)"
}

last_success_age() {
  [ -f "$STAMP" ] || { echo 999999999; return; }
  echo $(( $(date -u +%s) - $(cat "$STAMP") ))
}

case "${1:-}" in
  once)
    backup_once || exit 1
    ;;
  schedule)
    log "planifiée chaque jour à $BACKUP_AT UTC, $KEEP_DAILY quotidiennes et $KEEP_WEEKLY hebdomadaires gardées"
    # Pas de sauvegarde depuis plus d'un jour (premier démarrage, serveur arrêté) : tout de suite
    if [ "$(last_success_age)" -gt 86400 ]; then
      backup_once || true
    elif [ -f "$STAMP" ]; then
      write_metrics "$(cat "$STAMP")" "$(ls -1 "$DAILY"/*.dump | sort -r | head -n 1 | xargs wc -c | awk '{print $1}')"
    fi
    while true; do
      if [ "$(date -u +%H:%M)" = "$BACKUP_AT" ] && [ "$(last_success_age)" -gt 3600 ]; then
        backup_once || true
      fi
      sleep 30
    done
    ;;
  health)
    [ "$(last_success_age)" -lt 93600 ]
    ;;
  restore)
    file="${2:?indique le fichier .dump à restaurer}"
    [ -f "$file" ] || { echo "fichier introuvable : $file" >&2; exit 1; }
    log "restauration de $(basename "$file") dans $PGDATABASE (les données actuelles sont remplacées)"
    pg_restore --clean --if-exists --no-owner --single-transaction --dbname="$PGDATABASE" "$file"
    log "restauration terminée"
    ;;
  *)
    echo "usage : backup.sh schedule | once | health | restore FICHIER" >&2
    exit 2
    ;;
esac
