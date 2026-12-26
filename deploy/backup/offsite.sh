#!/bin/sh
# =================================================================
#  Copie des sauvegardes hors du serveur (service « backup-distant »,
#  profil sauvegarde-distante), vers un stockage compatible S3 :
#  Backblaze B2, Scaleway, OVH, Cloudflare R2, AWS…
#
#  Toutes les heures : « rclone copy », jamais « sync » : si le serveur est
#  compromis et ses sauvegardes effacées, les copies distantes restent.
#  Les copies plus vieilles que BACKUP_REMOTE_KEEP_DAYS sont ensuite supprimées.
#
#  Connexion : variables RCLONE_CONFIG_DISTANT_* (voir docs/deploiement.md)
#  BACKUP_REMOTE_PATH  bucket/dossier distant, par exemple pipeline-sauvegardes/prod
# =================================================================
set -u
: "${BACKUP_REMOTE_PATH:?définis BACKUP_REMOTE_PATH (bucket/dossier)}"
KEEP_DAYS="${BACKUP_REMOTE_KEEP_DAYS:-60}"
METRICS_DIR="${METRICS_DIR:-}"

log() { echo "$(date -u +%Y-%m-%dT%H:%M:%SZ) backup-distant: $*"; }

write_metric() {
  [ -n "$METRICS_DIR" ] || return 0
  tmp="$METRICS_DIR/.offsite.prom.$$"
  {
    echo "# HELP pipeline_backup_offsite_last_success_timestamp_seconds Dernière copie réussie des sauvegardes hors du serveur."
    echo "# TYPE pipeline_backup_offsite_last_success_timestamp_seconds gauge"
    echo "pipeline_backup_offsite_last_success_timestamp_seconds $(date -u +%s)"
  } > "$tmp" && mv "$tmp" "$METRICS_DIR/offsite.prom"
}

log "copie toutes les heures vers distant:$BACKUP_REMOTE_PATH, $KEEP_DAYS jours gardés"
while true; do
  # Seulement les fichiers .dump terminés. Règles appliquées dans l'ordre :
  # fichiers cachés (partiels) exclus, puis les .dump des sous-dossiers, rien d'autre.
  if rclone copy /backups "distant:$BACKUP_REMOTE_PATH" --filter "- .*" --filter "+ */*.dump" --filter "- **" \
    --stats-one-line -v \
    && rclone delete "distant:$BACKUP_REMOTE_PATH" --min-age "${KEEP_DAYS}d" --filter "+ */*.dump" --filter "- **"; then
    write_metric
    log "copie réussie"
  else
    log "ÉCHEC de la copie (nouvel essai dans une heure)"
  fi
  sleep 3600
done
