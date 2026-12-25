---
title: Écrire le script de sauvegarde et le faire valider par ShellCheck
points: 30
checks:
  - name: "scripts/sauvegarde.sh passe ShellCheck sans aucun avertissement"
    run: |-
      shellcheck scripts/sauvegarde.sh
  - name: "Il commence par un shebang et set -euo pipefail"
    run: |-
      head -5 scripts/sauvegarde.sh | grep -c -e '^#!/usr/bin/env bash$' -e '^set -euo pipefail$'
    expect:
      equals: "2"
  - name: "Il est installé dans /usr/local/bin, exécutable"
    run: |-
      stat -c '%U %a' /usr/local/bin/memo-sauvegarde
    expect:
      equals: "root 755"
hints:
  - "ShellCheck installé au chapitre 6 ; sinon : sudo apt install -y shellcheck"
  - "Chaque avertissement a un code (SC2086…) : https://www.shellcheck.net/wiki/SC2086 l'explique."
---

Crée `~/serveur/scripts/sauvegarde.sh` :

```bash
#!/usr/bin/env bash
# Archive les données de Mémo et ne garde que les plus récentes.
set -euo pipefail

source_dir="${MEMO_DATA_DIR:-/srv/memo/data}"
backup_dir="${MEMO_BACKUP_DIR:-/srv/memo/sauvegardes}"
keep="${MEMO_BACKUP_KEEP:-7}"

mkdir -p "$backup_dir"
archive="$backup_dir/memo-$(date +%Y%m%d-%H%M%S).tar.gz"
tar -czf "$archive" -C "$(dirname "$source_dir")" "$(basename "$source_dir")"
echo "sauvegarde créée : $archive ($(du -h "$archive" | cut -f1))"

# Rotation : du plus récent au plus ancien, on supprime au-delà de $keep
find "$backup_dir" -maxdepth 1 -name 'memo-*.tar.gz' -printf '%T@ %p\n' \
  | sort -rn | tail -n +"$((keep + 1))" | cut -d' ' -f2- \
  | xargs -r rm -v --
```

```bash
cd ~/serveur
nano scripts/sauvegarde.sh
shellcheck scripts/sauvegarde.sh && echo "ShellCheck : rien à signaler"
sudo install -o root -g root -m 755 scripts/sauvegarde.sh /usr/local/bin/memo-sauvegarde
```

Essaie d'abîmer le script pour voir ShellCheck réagir : retire les guillemets autour de `"$archive"`, relance `shellcheck`, puis remets-les.
