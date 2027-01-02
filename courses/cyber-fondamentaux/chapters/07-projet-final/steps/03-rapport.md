---
title: Le rapport
points: 30
checks:
  - name: "audit/rapport.md a ses cinq parties"
    run: |-
      grep -cE "^## (Résumé pour la direction|Cadre du test|Constats|Corrections vérifiées|Ce qui reste à faire)$" audit/rapport.md
    expect:
      equals: "5"
  - name: "Le résumé se lit en une minute (40 à 180 mots), sans commande ni jargon"
    run: |-
      python3 - <<'PY'
      import re
      t = open("audit/rapport.md", encoding="utf-8").read().split("## Résumé pour la direction")[1].split("\n## ")[0]
      jargon = re.findall(r"curl|scrypt|JSON|HTTP|\b4\d\d\b|`", t)
      print("longueur ok" if 40 <= len(t.split()) <= 180 else f"{len(t.split())} mots", "| clair" if not jargon else f"| à reformuler : {sorted(set(jargon))}")
      PY
    expect:
      equals: "longueur ok | clair"
  - name: "Les constats couvrent les cinq problèmes, dont l'export public"
    run: |-
      python3 - <<'PY'
      import re
      t = open("audit/rapport.md", encoding="utf-8").read().lower().split("## constats")[1].split("\n## ")[0]
      print(sum(bool(re.search(m, t)) for m in (r"mot de passe", r"essai|tentative", r"debug|débogage", r"en-?t[êe]te", r"export")), "sur 5")
      PY
    expect:
      equals: "5 sur 5"
  - name: "Le rapport ne contient ni mot de passe, ni empreinte, ni numéro de patient"
    run: |-
      grep -cE 'akwaba2024|scrypt\$|07 00 00|P0[0-9]{3}' audit/rapport.md
    expect:
      equals: "0"
hints:
  - "Le résumé répond à trois questions : que risquait-on, qu'est-ce qui est réglé, que faut-il décider."
  - "Ce qui reste à faire : le labo ne règle pas tout. Second facteur, sauvegarde hors du serveur, alerte sur les échecs de connexion, suite de la notification…"
---

Un audit que personne ne comprend ne corrige rien. Ton rapport a **deux lecteurs** : la directrice, qui lira la première page et décidera d'un budget, et le technicien, qui refera tes tests.

**À toi** : écris `audit/rapport.md`, avec ces parties :

- `## Résumé pour la direction` : la situation, le risque pour les patients, ce que tu recommandes. Ni commande, ni sigle ;
- `## Cadre du test` : la cible, les dates, qui a autorisé, ce qui était exclu ;
- `## Constats` : les cinq problèmes (les quatre de l'audit, et l'export public du chapitre 2), par gravité, avec leur preuve ;
- `## Corrections vérifiées` : ce qui a changé, et comment tu sais que cela tient ;
- `## Ce qui reste à faire` : ce que tu n'as **pas** testé ou pas réglé. Cette partie fait la différence entre un rapport honnête et une publicité.

Relis-le en te mettant à la place de chacun des deux lecteurs. Puis garde-le : c'est la première pièce de ton portfolio, la « preuve » de ton plan du chapitre 5. Précise bien qu'il s'agit d'un labo et d'une clinique fictive.

Quand tu as fini, `docker compose down` arrête le site.

➡️ **La suite du parcours** : si Linux ou le réseau te manquent encore, commence par ces deux cours. Sinon, **DevSecOps** montre comment trouver ces problèmes automatiquement, avant la mise en production.
