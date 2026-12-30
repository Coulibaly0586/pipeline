---
title: Le rapport du jour
points: 40
checks:
  - name: "outils/rapport.sh écrit rapports/rapport-<date du jour>.md"
    run: |-
      ./outils/rapport.sh > /dev/null 2>&1 && test -s "rapports/rapport-$(date +%F).md" && echo présent
    expect:
      equals: "présent"
  - name: "Le nombre de notes annoncé est le vrai"
    run: |-
      annonce=$(grep -oE '^- Notes : [0-9]+$' "rapports/rapport-$(date +%F).md" | grep -oE '[0-9]+$'); reel=$(curl -s http://127.0.0.1:8097/notes | jq length); [ "$annonce" = "$reel" ] && echo juste || echo "annoncé ${annonce:-rien}, réel $reel"
    expect:
      equals: "juste"
  - name: "La dernière note annoncée est la vraie"
    run: |-
      annonce=$(sed -n 's/^- Dernière note : //p' "rapports/rapport-$(date +%F).md"); reel=$(curl -s http://127.0.0.1:8097/notes | jq -r '.[-1].texte'); [ "$annonce" = "$reel" ] && echo juste || echo "annoncé « $annonce », réel « $reel »"
    expect:
      equals: "juste"
  - name: "La santé de Mémo y figure (le verdict de sante.sh)"
    run: |-
      grep -cE '^- Santé : (OK|ATTENTION|CRITIQUE)' "rapports/rapport-$(date +%F).md"
    expect:
      equals: "1"
  - name: "ShellCheck n'a rien à signaler"
    run: |-
      shellcheck -x outils/exporter.sh outils/rapport.sh && echo propre
    expect:
      equals: "propre"
hints:
  - "Le here-doc : cat > \"$fichier\" <<EOF … EOF, avec les variables calculées avant."
  - "La santé : verdict=$(./outils/sante.sh || true) : sans le || true, set -e arrête tout sur ATTENTION."
---

Écris `outils/rapport.sh`, qui produit `rapports/rapport-<date du jour>.md` avec un here-doc :

```markdown
# Rapport Mémo du 2026-12-31

- Santé : OK 4 ms
- Notes : 12
- Dernière note : Acheter du café, du thé et des "petits gâteaux"
- Plus longue note : 58 caractères
```

Les chiffres viennent de Mémo (`jq`) et de ta sonde (`sante.sh`) : rien n'est écrit à la main.

```bash
cd ~/memo-bash
chmod +x outils/rapport.sh
./outils/rapport.sh && cat "rapports/rapport-$(date +%F).md"
```
