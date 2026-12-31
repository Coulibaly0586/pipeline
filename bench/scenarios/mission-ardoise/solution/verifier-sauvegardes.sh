#!/usr/bin/env bash
# verifier-sauvegardes.sh <dossier> : vérifie un bucket de sauvegardes sans rien y modifier.
# Signale tous les problèmes, puis sort en erreur s'il y en a eu au moins un.
set -uo pipefail
dossier="$(cd "${1:?usage : verifier-sauvegardes.sh <dossier>}" && pwd)"
problemes=0
ko() { echo "KO  $*"; problemes=$(( problemes + 1 )); }
ok() { echo "OK  $*"; }

# 1. Les sommes de contrôle : rien ne manque, rien n'a changé
while IFS= read -r ligne; do
  case "$ligne" in
    *": OK") ;;
    *) ko "somme de contrôle : ${ligne#./}" ;;
  esac
done < <(cd "$dossier" && sha256sum -c SHA256SUMS 2> /dev/null)

# 2. Chaque dump, relu en entier, avec la version de la sauvegarde de base
version=$(tar -xzOf "$dossier/base/base.tar.gz" PG_VERSION 2> /dev/null || echo 17)
for f in "$dossier"/quotidien/*.dump; do
  if docker run --rm -v "$dossier:/bucket:ro" "postgres:$version-alpine" \
       pg_restore -f /dev/null "/bucket/quotidien/$(basename "$f")" > /dev/null 2>&1; then
    ok "dump relu en entier : $(basename "$f")"
  else
    ko "dump illisible ou tronqué : $(basename "$f")"
  fi
done

# 3. La continuité des archives WAL (segments de 16 Mo, une seule ligne temporelle)
precedent=""
for f in $(ls "$dossier/wal" | grep -E '^[0-9A-F]{24}$' | sort); do
  n=$(( 16#${f:8:8} * 256 + 16#${f:16:8} ))
  if [ -n "$precedent" ]; then
    for (( m = precedent + 1; m < n; m++ )); do
      ko "segment de WAL manquant : $(printf '%s%08X%08X' "${f:0:8}" $(( m / 256 )) $(( m % 256 )))"
    done
  fi
  precedent=$n
done
[ -n "$precedent" ] && ok "archives WAL examinées jusqu'au segment $(ls "$dossier/wal" | grep -E '^[0-9A-F]{24}$' | sort | tail -n 1)"

if [ "$problemes" -gt 0 ]; then
  echo "$problemes problème(s) : ces sauvegardes ne permettent pas une restauration complète" >&2
  exit 1
fi
echo "sauvegardes vérifiées"
