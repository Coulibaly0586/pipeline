---
title: La vie des clés
points: 25
checks:
  - name: "echange/cles.csv recense toutes les clés du dossier cles/, sans en oublier"
    run: |-
      python3 - <<'PY'
      import csv
      from pathlib import Path
      r = {x["fichier"]: x for x in csv.DictReader(open("echange/cles.csv", encoding="utf-8"))}
      vues = {f.name for f in Path("cles").iterdir() if f.suffix in (".key", ".pub")}
      print("complet" if vues <= set(r) else "manquent : " + ", ".join(sorted(vues - set(r))))
      PY
    expect:
      equals: "complet"
  - name: "Chaque clé a son type, son responsable et une rotation prévue"
    run: |-
      python3 - <<'PY'
      import csv
      r = list(csv.DictReader(open("echange/cles.csv", encoding="utf-8")))
      bon = lambda x: x["type"] in (("publique",) if x["fichier"].endswith(".pub") else ("privee", "secrete")) and len(x["responsable"]) > 2 and 1 <= int(x["rotation_jours"]) <= 1100
      print("juste" if all(map(bon, r)) else "à revoir : " + ", ".join(x["fichier"] for x in r if not bon(x)))
      PY
    expect:
      equals: "juste"
  - name: "echange/procedure.md a ses quatre parties"
    run: |-
      grep -cE '^## (Créer|Ranger|Renouveler|Une clé est volée)$' echange/procedure.md
    expect:
      equals: "4"
  - name: "Un .gitignore empêche de publier les clés secrètes"
    run: |-
      t=$(mktemp -d); cp .gitignore "$t/"; (cd "$t" && git init -q && for f in cles/lagune.key cles/lagune.pub pki/racine.key tls/serveur/serveur.key echange.py; do git check-ignore -q "$f" && echo "non" || echo "oui"; done) | xargs; rm -rf "$t"
    expect:
      equals: "non oui non non oui"
hints:
  - "Une clé symétrique (sceau, coffre, jetons) est « secrete », partagée ou non ; une clé de paire est « privee » ou « publique »."
  - "Dans .gitignore, *.key ignore ce nom dans tous les dossiers."
---

Le programme est la partie facile. Dans la vraie vie, ce sont les **clés** qui posent problème : oubliées sur un vieux serveur, jamais renouvelées, connues d'un prestataire parti.

**À toi** :

1. `echange/cles.csv` recense **tous** les fichiers `.key` et `.pub` de `cles/`, avec l'en-tête `fichier,type,responsable,rotation_jours`. Le type vaut `privee`, `publique` ou `secrete` (clé symétrique) ;
2. `echange/procedure.md`, pour l'équipe, en quatre parties : `## Créer`, `## Ranger`, `## Renouveler` (comment changer la clé de Lagune **sans perdre de colis** ?), `## Une clé est volée` (qui prévenir, dans quel ordre agir, que deviennent les anciens colis ?) ;
3. `.gitignore`, pour qu'aucune clé secrète ne parte un jour dans un dépôt. Les clés publiques, elles, peuvent y être.

Pour `## Renouveler`, pense au recouvrement : pendant quelques jours, Lagune accepte l'ancienne **et** la nouvelle clé, puis **détruit** l'ancienne.

Quand tu as fini, `docker compose down` arrête le site.

➡️ **La suite du parcours** : le cours **Vault** range ces clés dans un vrai coffre, avec accès suivis et rotation automatique.
