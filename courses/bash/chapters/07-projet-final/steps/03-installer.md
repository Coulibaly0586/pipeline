---
title: memo-ops, une vraie commande
points: 25
checks:
  - name: "memo-ops est installé dans ~/.local/bin (un lien vers ~/memo-bash/memo-ops)"
    run: |-
      [ "$(readlink -f "$HOME/.local/bin/memo-ops")" = "$(readlink -f "$HOME/memo-bash/memo-ops")" ] && echo installé
    expect:
      equals: "installé"
  - name: "~/.local/bin est dans le PATH d'un nouveau terminal"
    run: |-
      bash -ic 'command -v memo-ops' 2> /dev/null | tail -n 1
    expect:
      contains: ".local/bin/memo-ops"
  - name: "memo-ops marche depuis n'importe quel dossier"
    run: |-
      cd / && "$HOME/.local/bin/memo-ops" sante 100000 200000 2>&1 | cut -d' ' -f1
    expect:
      equals: "OK"
  - name: "Tous les scripts passent ShellCheck"
    run: |-
      shellcheck -x memo-ops outils/*.sh && echo propre
    expect:
      equals: "propre"
hints:
  - "ln -sf \"$HOME/memo-bash/memo-ops\" ~/.local/bin/memo-ops"
  - "~/.local/bin absent du PATH : grep -qs '.local/bin' ~/.bashrc || echo 'export PATH=\"$HOME/.local/bin:$PATH\"' >> ~/.bashrc"
  - "Depuis un autre dossier, memo-ops ne trouve pas outils/ ? readlink -f \"$0\" donne le vrai fichier derrière le lien."
---

Installe `memo-ops` comme une vraie commande :

- un **lien symbolique** `~/.local/bin/memo-ops` vers `~/memo-bash/memo-ops` ;
- `~/.local/bin` dans le `PATH`, aussi pour les prochains terminaux ;
- `memo-ops` marche depuis n'importe quel dossier.

```bash
mkdir -p ~/.local/bin
# … le lien, et le PATH
cd /
memo-ops aide
memo-ops rapport && ls ~/memo-bash/rapports/
```

✔️ **Fin du cours.** Une fois les sept chapitres validés, le certificat « Bash - scripter et automatiser » s'ajoute à ton profil.
