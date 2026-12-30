---
title: Un code de sortie qui dit la vérité
points: 40
checks:
  - name: "Mémo répond : verifier.sh réussit (code 0)"
    run: |-
      ./outils/verifier.sh > /dev/null 2>&1; echo "code=$?"
    expect:
      equals: "code=0"
  - name: "Mémo injoignable (MEMO_URL vers un port fermé) : code 1"
    run: |-
      MEMO_URL=http://127.0.0.1:9 ./outils/verifier.sh > /dev/null 2>&1; echo "code=$?"
    expect:
      equals: "code=1"
  - name: "Le message d'échec part sur la sortie d'erreur"
    run: |-
      MEMO_URL=http://127.0.0.1:9 ./outils/verifier.sh 2> /dev/null | wc -c
    expect:
      equals: "0"
  - name: "Une page qui n'existe pas (erreur HTTP 404) est un échec aussi"
    run: |-
      MEMO_URL=http://127.0.0.1:8097/nulle-part ./outils/verifier.sh > /dev/null 2>&1; echo "code=$?"
    expect:
      equals: "code=1"
hints:
  - "url=\"${MEMO_URL:-http://127.0.0.1:8097}\" : la valeur par défaut, remplaçable par l'environnement."
  - "Sans -f, curl renvoie 0 même sur une erreur 404 : curl -sf."
---

Écris `outils/verifier.sh`, qui répond à une seule question : **Mémo va-t-il bien ?**

- l'adresse vient de `MEMO_URL`, avec `http://127.0.0.1:8097` par défaut ;
- il interroge `$url/sante` ;
- si ça répond : « Mémo répond », code **0** ;
- sinon (injoignable, ou réponse d'erreur HTTP) : « Mémo injoignable : <url> » **sur la sortie d'erreur**, code **1**.

```bash
cd ~/memo-bash
chmod +x outils/verifier.sh
./outils/verifier.sh; echo "code : $?"
MEMO_URL=http://127.0.0.1:9 ./outils/verifier.sh; echo "code : $?"
./outils/verifier.sh && echo "on peut continuer"
```

C'est ce code de sortie qu'un autre script, une tâche planifiée ou une CI utilisera pour décider : il doit dire la vérité.
