---
title: Des tests avec bats
points: 35
checks:
  - name: "Les tests de tests/memo-ops.bats passent tous"
    run: |-
      bats tests/memo-ops.bats
    expect:
      exit_code: 0
  - name: "Au moins 6 tests"
    run: |-
      grep -c '^@test ' tests/memo-ops.bats
    expect:
      gt: 5
  - name: "Les cas d'erreur sont testés (un test attend le code 2, un autre le code 1)"
    run: |-
      echo "$(grep -cE 'status" -eq 2|status -eq 2' tests/memo-ops.bats) $(grep -cE 'status" -eq 1|status -eq 1' tests/memo-ops.bats)" | awk '{print ($1 > 0 && $2 > 0) ? "oui" : "non"}'
    expect:
      equals: "oui"
  - name: "Les tests attrapent une régression : un memo-ops cassé les fait échouer"
    run: |-
      t=$(mktemp -d); cp -r memo-ops outils tests "$t/"; printf '#!/usr/bin/env bash\nexit 0\n' > "$t/memo-ops"; (cd "$t" && bats tests/memo-ops.bats > /dev/null 2>&1); code=$?; rm -rf "$t"; [ "$code" -ne 0 ] && echo "régression attrapée" || echo "les tests passent même avec un memo-ops vide"
    expect:
      equals: "régression attrapée"
hints:
  - "Pas de bats ? sudo apt install -y bats"
  - "Les tests lancent ./memo-ops : ils s'exécutent depuis ~/memo-bash (bats tests/memo-ops.bats)."
  - "Pour un cas d'erreur sans toucher au vrai Mémo : MEMO_URL=http://127.0.0.1:9 run ./memo-ops sauvegarder"
---

Écris `tests/memo-ops.bats`, au moins **six** tests, dont :

- l'aide (code 0) et une sous-commande inconnue (code **2**) ;
- la sonde : OK avec des seuils larges, CRITIQUE avec des seuils à 0 ;
- un échec attendu, avec le code **1** (une sauvegarde quand Mémo est injoignable, par exemple) ;
- l'en-tête de l'export.

```bash
cd ~/memo-bash
mkdir -p tests
bats tests/memo-ops.bats
```

Puis vérifie que tes tests servent à quelque chose : casse volontairement `memo-ops` (remplace `exit 2` par `exit 0`), relance `bats`, regarde un test échouer, et répare.
