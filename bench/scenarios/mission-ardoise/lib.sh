# Fonctions communes aux scénarios de la mise en situation Ardoise (machine jetable avec Docker).
# Dossier courant : ~/ardoise. La solution de référence est dans solution/ ; le reste vient des blocs du cours.
set -Eeuo pipefail
S="$(cd "$(dirname "${BASH_SOURCE[0]}")/solution" && pwd)"
diagnostic() {
  echo "--- diagnostic ---" >&2
  docker compose ps -a --format '{{.Service}} {{.State}} {{.Status}}' >&2 2> /dev/null || true
  docker compose logs --tail 8 db >&2 2> /dev/null || true
}
trap 'diagnostic; echo "échec : ${BASH_SOURCE[0]##*/} ligne $LINENO : $BASH_COMMAND" >&2' ERR
block() { python3 "$BENCH_REPO/bench/block.py" mission-ardoise "$@"; }
run_block() { local body; body=$(block "$@" | sed 's/docker compose exec /docker compose exec -T /g'); bash -euo pipefail -c "$body"; }

q() { docker compose exec -T db psql -U postgres -d ardoise -tAc "$1"; }

# Ce que le bucket simulé contient (les dates et le segment perdu changent à chaque génération)
dump_tronque() { ls hors-site/quotidien/ardoise-*.dump | sort | tail -n 1 | xargs basename; }
dump_utilisable() { ls hors-site/quotidien/ardoise-*.dump | sort | head -n 1 | xargs basename; }
segment_manquant() { (cd hors-site && { sha256sum -c SHA256SUMS 2> /dev/null || true; } | grep -v ': OK$' | grep -oE '[0-9A-F]{24}' | head -n 1); }
derniere_ecriture() { grep ' app ' journal-hebergeur.txt | cut -c1-23; }
derniere_recuperee() { q "SELECT to_char(max(cree_le) AT TIME ZONE 'UTC', 'HH24:MI:SS') FROM notes"; }

ecrire_message() {
  local d; d=$(derniere_recuperee)
  cat > livrables/message-ecoles.md <<EOF
Objet : Ardoise est de retour : notes à ressaisir

Bonjour,

Hier après-midi, un incendie chez notre hébergeur a détruit le serveur d'Ardoise. Le service est rétabli.

Les notes saisies hier entre ${d:0:2} h ${d:3:2} et 14 h 28 (heure UTC) n'ont pas pu être récupérées.
Merci de les ressaisir. Tout ce qui a été saisi avant reste intact.

Pour toute question : support@ardoise.example.

L'équipe Ardoise
EOF
}

ecrire_post_mortem() {
  local d s; d=$(derniere_recuperee); s=$(segment_manquant)
  cat > livrables/post-mortem.md <<EOF
# Post-mortem : perte du serveur bm-ardoise-01

## Résumé
Un incendie chez l'hébergeur a détruit le serveur de production. La base a été reconstruite depuis le bucket ;
les notes saisies entre ${d:0:5} et 14:28 UTC sont perdues.

## Chronologie
- avant-hier 02:04 UTC : dump quotidien réussi.
- hier 02:03 UTC : disque des sauvegardes plein, dump tronqué, cron en « code 0 ».
- hier 02:31 UTC : sauvegarde de base complète.
- hier 11:58 UTC : rclone échoue sur le segment $s, sans nouvelle tentative.
- hier 14:28 UTC : dernière écriture de l'application.
- hier 14:37 UTC : incendie, serveur détruit.
- aujourd'hui 09:32 : base reconstruite et vérifiée.

## Impact
- RPO réel : 4 h 29 min.
- RTO réel : 19 h ; RTO technique mesuré : voir livrables/essai.log.

## Causes
- Le dump tronqué (disque plein) a été accepté : rien ne relisait le fichier.
- Le segment de WAL $s a manqué : rclone ne réessayait pas et n'alertait personne.
- La restauration n'avait jamais été jouée ; la documentation était fausse.

## Ce qui a bien marché
- La sauvegarde de base et l'archivage continu ont sauvé la matinée.

## Actions
- Lancer outils/verifier-sauvegardes.sh chaque nuit, avec alerte (porteur : Karim, échéance : 15 janvier)
- Faire réessayer la synchronisation des WAL et alerter au premier échec (porteur : Karim, échéance : 15 janvier)
- Restaurer chaque mois avec restaurer.sh dans un projet neuf (porteur : l'astreinte, échéance : 1er février)
EOF
}
