#!/usr/bin/env bash
# recuperer.sh : « télécharge » le contenu du bucket de sauvegardes d'Ardoise dans ./hors-site
#
# Le bucket n'existe pas vraiment : ce script rejoue la vie de l'ancien serveur (PostgreSQL 17,
# deux nuits de sauvegardes, une journée de notes, puis l'incendie) dans un conteneur jetable,
# et ne garde que ce qui avait été copié hors site. Il ne touche à rien d'autre sur ta machine.
set -euo pipefail
cible="${1:-hors-site}"
{ [ -e "$cible" ] || [ -e journal-hebergeur.txt ]; } && { echo "$cible ou journal-hebergeur.txt existe déjà : rien n'est écrasé" >&2; exit 1; }

nom="ardoise-ancien-$$"
nettoyer() { docker rm -f "$nom" > /dev/null 2>&1 || true; docker volume rm "$nom-archives" > /dev/null 2>&1 || true; }
trap nettoyer EXIT

echo "Connexion au bucket ardoise-sauvegardes…"
docker volume create "$nom-archives" > /dev/null
# Le dossier des archives appartient à postgres AVANT le démarrage : sinon les premiers archivages
# échouent, et l'archiveur attend une minute avant de réessayer
docker run --rm -v "$nom-archives:/archives" postgres:17-alpine chown postgres:postgres /archives
docker run -d --name "$nom" -e POSTGRES_PASSWORD=ancien -e POSTGRES_DB=ardoise \
  -v "$nom-archives:/archives" postgres:17-alpine \
  postgres -c wal_level=replica -c archive_mode=on -c archive_timeout=0 \
  -c "archive_command=test ! -f /archives/%f && cp %p /archives/%f" > /dev/null
for _ in $(seq 60); do docker exec "$nom" pg_isready -U postgres -d ardoise > /dev/null 2>&1 && break; sleep 1; done
sleep 2
q() { docker exec -i "$nom" psql -U postgres -d ardoise -v ON_ERROR_STOP=1 -qtAX -c "$1"; }

# L'application : des écoles, leurs classes, et les notes des élèves
docker exec -i "$nom" psql -U postgres -d ardoise -v ON_ERROR_STOP=1 -q <<'SQL'
CREATE ROLE ardoise_app LOGIN PASSWORD 'ardoise-app-2019';
CREATE TABLE ecoles (id int PRIMARY KEY, nom text NOT NULL);
CREATE TABLE notes (
  id        bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  ecole_id  int NOT NULL REFERENCES ecoles,
  texte     text NOT NULL,
  cree_le   timestamptz NOT NULL DEFAULT now()
);
GRANT SELECT, INSERT, UPDATE, DELETE ON ecoles, notes TO ardoise_app;
INSERT INTO ecoles VALUES (1, 'École Jules-Ferry'), (2, 'Collège Aimé-Césaire'), (3, 'Lycée Marie-Curie');
SQL

mkdir -p "$cible/quotidien" "$cible/base" "$cible/wal"
journal="journal-hebergeur.txt"      # envoyé par l'hébergeur : il n'est pas dans le bucket
# L'horloge de l'histoire : l'incendie a eu lieu hier à 14 h 37 (UTC), la veille, c'est avant-hier
J=$(date -u -d yesterday +%F); V=$(date -u -d '2 days ago' +%F)
ligne() { echo "$1  $2" >> "$journal.tmp"; }
# Les 1 000 notes des mois précédents
q "INSERT INTO notes (ecole_id, texte, cree_le) SELECT 1 + n % 3, 'archive ' || n, timestamptz '$V 00:00:00+00' - (1001 - n) * interval '6 hours' FROM generate_series(1, 1000) AS n"

# Nuit 1 (avant-hier, 2 h) : sauvegarde logique complète, réussie
docker exec "$nom" pg_dump -U postgres -Fc ardoise > "$cible/quotidien/ardoise-$V.dump"
docker exec "$nom" pg_dumpall -U postgres --globals-only > "$cible/quotidien/globals-$V.sql"
ligne "$V 02:04:11 UTC" "cron        sauvegarde quotidienne : pg_dump terminé (code 0)"

# La veille : 100 notes, puis la nuit 2. Le disque est plein : le dump est tronqué, mais le cron ne vérifie rien
q "INSERT INTO notes (ecole_id, texte, cree_le) SELECT 1 + n % 3, 'veille ' || n, timestamptz '$V 08:00:00+00' + (n - 1) * interval '5 minutes' FROM generate_series(1, 100) AS n"
docker exec "$nom" pg_dump -U postgres -Fc ardoise > "$cible/quotidien/ardoise-$J.dump.complet"
taille=$(wc -c < "$cible/quotidien/ardoise-$J.dump.complet")
head -c $(( taille * 55 / 100 )) "$cible/quotidien/ardoise-$J.dump.complet" > "$cible/quotidien/ardoise-$J.dump"
rm "$cible/quotidien/ardoise-$J.dump.complet"
docker exec "$nom" pg_dumpall -U postgres --globals-only > "$cible/quotidien/globals-$J.sql"
ligne "$J 02:03:52 UTC" "kernel      /var/backups : No space left on device"
ligne "$J 02:04:09 UTC" "cron        sauvegarde quotidienne : pg_dump terminé (code 0)"

# La sauvegarde de base de la nuit 2 (physique), elle, est complète
docker exec "$nom" sh -c 'rm -rf /tmp/base && pg_basebackup -U postgres -D /tmp/base -Ft -z -X fetch'
docker cp "$nom:/tmp/base/base.tar.gz" "$cible/base/base.tar.gz"
ligne "$J 02:31:40 UTC" "cron        pg_basebackup terminé (code 0)"

# Le jour de l'incendie : trois lots de notes (8 h-10 h, 10 h-12 h, 12 h-14 h 30), chacun dans son segment de WAL
q "INSERT INTO notes (ecole_id, texte, cree_le) SELECT 1 + n % 3, 'jour lot 1 - ' || n, timestamptz '$J 08:00:00+00' + (n - 1) * interval '72 seconds' FROM generate_series(1, 100) AS n"
q "SELECT pg_switch_wal()" > /dev/null
q "INSERT INTO notes (ecole_id, texte, cree_le) SELECT 1 + n % 3, 'jour lot 2 - ' || n, timestamptz '$J 10:00:00+00' + (n - 1) * interval '72 seconds' FROM generate_series(1, 100) AS n"
perdu=$(q "SELECT pg_walfile_name(pg_current_wal_lsn())")      # le segment du lot 2 : celui que rclone perdra
q "SELECT pg_switch_wal()" > /dev/null
q "INSERT INTO notes (ecole_id, texte, cree_le) SELECT 1 + n % 3, 'jour lot 3 - ' || n, timestamptz '$J 12:00:00+00' + (n - 1) * interval '90 seconds' FROM generate_series(1, 100) AS n"
dernier=$(q "SELECT pg_walfile_name(pg_current_wal_lsn())")
q "SELECT pg_switch_wal()" > /dev/null
# Attendre que l'archiveur ait copié le segment du lot 3 (sur une machine lente, il prend du retard)
archive=""
for _ in $(seq 180); do
  archive=$(q "SELECT coalesce(last_archived_wal, '') >= '$dernier' FROM pg_stat_archiver")
  [ "$archive" = t ] && break
  sleep 1
done
[ "$archive" = t ] || { echo "l'archivage du WAL n'a pas suivi : $(q "SELECT last_archived_wal, last_failed_wal FROM pg_stat_archiver")" >&2; exit 1; }
ligne "$J 11:58:31 UTC" "sync        rclone wal/ : 1 fichier en erreur (connection reset by peer), aucune nouvelle tentative"
ligne "$J 14:28:30 UTC" "app         dernière écriture réussie dans les journaux de l'application"
ligne "$J 14:37:02 UTC" "datacenter  alarme incendie, salle 3 : coupure électrique de la rangée B"
ligne "$J 14:41:15 UTC" "datacenter  bm-ardoise-01 : hors ligne, matériel détruit"
{ echo "# Journal de l'hébergeur (extrait), serveur bm-ardoise-01"; sort "$journal.tmp"; } > "$journal"; rm "$journal.tmp"

# La documentation de l'ancien administrateur : datée, et fausse sur un point
cat > "$cible/LISEZMOI.txt" <<'TXT'
Serveur bm-ardoise-01 — notes d'exploitation (Julien, mars 2023)

- PostgreSQL 16 (image postgres:16-alpine), base « ardoise », rôle applicatif ardoise_app
- Sauvegardes : pg_dump chaque nuit + pg_basebackup + archivage WAL continu
- Tout est copié chaque nuit dans le bucket ardoise-sauvegardes (rclone)
- Pour restaurer : pg_restore du dernier dump, ça suffit

TODO : tester une restauration un jour
TXT

# La copie hors site : les archives WAL… sauf une, perdue pendant un transfert raté (personne n'a regardé)
docker cp "$nom:/archives/." "$cible/wal/"
rm -f "$cible/wal/"*.partial
# Les archives sortent du conteneur en lecture réservée à leur propriétaire : le bucket, lui, est lisible
chmod -R a+rX "$cible"
# Les sommes de contrôle sont calculées sur le serveur, avant l'envoi
(cd "$cible" && find . -type f ! -name SHA256SUMS | sort | xargs sha256sum > SHA256SUMS)
rm -f "$cible/wal/$perdu"

echo "Bucket récupéré dans $cible/ ($(find "$cible" -type f | wc -l) fichiers), et journal-hebergeur.txt"
echo "C'est la seule copie qui existe : n'y modifie rien."
