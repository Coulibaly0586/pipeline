## La démarche

`memo-ops` ne refait rien : il **aiguille** vers les scripts déjà écrits et testés, et laisse passer leurs arguments et leurs codes de sortie. Les tests verrouillent ce comportement ; l'installation par lien garde une seule copie du code.

## L'aiguilleur

```bash
#!/usr/bin/env bash
# memo-ops : la boîte à outils d'exploitation de Mémo
set -euo pipefail

outils="$(dirname "$(readlink -f "$0")")/outils"

aide() {
  cat <<'EOF'
memo-ops : la boîte à outils d'exploitation de Mémo

  memo-ops sante [att_ms] [crit_ms]   la sonde à trois états (OK, ATTENTION, CRITIQUE)
  memo-ops ajouter "texte"            ajoute une note
  memo-ops importer <fichier>         importe un fichier de notes, une par ligne
  memo-ops sauvegarder                sauvegarde les notes (verrou, nettoyage garanti)
  memo-ops exporter                   les notes en CSV, sur la sortie standard
  memo-ops rapport                    le rapport du jour, dans rapports/

L'adresse de Mémo : MEMO_URL (défaut http://127.0.0.1:8097).
EOF
}

commande="${1:-}"
[ "$#" -gt 0 ] && shift
case "$commande" in
  aide|-h|--help) aide ;;
  sante|ajouter|importer|sauvegarder|exporter|rapport) exec "$outils/$commande.sh" "$@" ;;
  *) aide >&2; exit 2 ;;
esac
```

## Les tests

```bash
#!/usr/bin/env bats
# tests/memo-ops.bats : à lancer depuis ~/memo-bash

@test "aide : code 0, toutes les sous-commandes" {
  run ./memo-ops aide
  [ "$status" -eq 0 ]
  [[ "$output" == *sauvegarder* ]]
}

@test "sous-commande inconnue : code 2" {
  run ./memo-ops nimporte-quoi
  [ "$status" -eq 2 ]
}

@test "sante, seuils larges : OK" {
  run ./memo-ops sante 100000 200000
  [ "$status" -eq 0 ]
  [[ "$output" == OK* ]]
}

@test "sante, seuils à 0 : CRITIQUE" {
  run ./memo-ops sante 0 0
  [ "$status" -eq 2 ]
}

@test "sauvegarde, Mémo injoignable : code 1" {
  MEMO_URL=http://127.0.0.1:9 run ./memo-ops sauvegarder
  [ "$status" -eq 1 ]
}

@test "export : l'en-tête du CSV" {
  run ./memo-ops exporter
  [ "$status" -eq 0 ]
  [ "${lines[0]}" = "date,texte" ]
}
```

## L'installation

```bash
mkdir -p ~/.local/bin
ln -sf "$HOME/memo-bash/memo-ops" ~/.local/bin/memo-ops
grep -qs '.local/bin' ~/.bashrc || echo 'export PATH="$HOME/.local/bin:$PATH"' >> ~/.bashrc
export PATH="$HOME/.local/bin:$PATH"
```

## Les erreurs fréquentes

- **`outils="$(dirname "$0")/outils"`** sans `readlink -f` : lancé par le lien de `~/.local/bin`, `memo-ops` cherche `~/.local/bin/outils`.
- **Appeler le script sans `exec`, et finir par `exit 0`** : `memo-ops sante` renvoie 0 même quand Mémo est en panne. Les codes de sortie doivent traverser.
- **`"$*"` au lieu de `"$@"`** : tous les arguments sont collés en un seul.
- **Des tests qui ne vérifient que le code 0** : un `memo-ops` vide les passe. Un bon jeu de tests vérifie aussi les erreurs.
- **Copier `memo-ops` dans `~/.local/bin`** au lieu d'un lien : la copie ne profite plus des corrections, et ne trouve plus `outils/`.
