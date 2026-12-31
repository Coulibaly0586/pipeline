---
title: Une sonde à trois états
points: 40
checks:
  - name: "Seuils larges (100 000 ms / 200 000 ms) : OK, code 0"
    run: |-
      sortie=$(./outils/sante.sh 100000 200000 2>&1); echo "$sortie code=$?"
    expect:
      matches: '^OK .*code=0$'
  - name: "Seuil d'attention à 0 ms : ATTENTION, code 1"
    run: |-
      sortie=$(./outils/sante.sh 0 200000 2>&1); echo "$sortie code=$?"
    expect:
      matches: '^ATTENTION .*code=1$'
  - name: "Seuils à 0 ms : CRITIQUE, code 2"
    run: |-
      sortie=$(./outils/sante.sh 0 0 2>&1); echo "$sortie code=$?"
    expect:
      matches: '^CRITIQUE .*code=2$'
  - name: "Mémo injoignable : CRITIQUE, code 2"
    run: |-
      sortie=$(MEMO_URL=http://127.0.0.1:9 ./outils/sante.sh 2>&1); echo "$sortie code=$?"
    expect:
      matches: '^CRITIQUE .*code=2$'
  - name: "Sans argument, les seuils par défaut (500 et 1000 ms) : OK"
    run: |-
      ./outils/sante.sh 2>&1 | cut -d' ' -f1
    expect:
      equals: "OK"
hints:
  - "Le temps de réponse : curl -o /dev/null -sf -w '%{time_total}' \"$url/sante\" donne des secondes à virgule (0.004215)."
  - "En millisecondes entières : awk -v t=\"$temps\" 'BEGIN { printf \"%d\", t * 1000 }'"
  - "Si curl échoue, il n'y a pas de temps à comparer : teste d'abord son code de sortie."
---

Écris `outils/sante.sh`, une sonde à trois états qui mesure le **temps de réponse** de Mémo :

```text
./outils/sante.sh [attention_ms] [critique_ms]      # par défaut : 500 et 1000
```

- Mémo injoignable : `CRITIQUE Mémo injoignable`, code **2** ;
- temps ≥ seuil critique : `CRITIQUE <temps> ms`, code **2** ;
- temps ≥ seuil d'attention : `ATTENTION <temps> ms`, code **1** ;
- sinon : `OK <temps> ms`, code **0**.

Le verdict est **le premier mot** de la ligne : c'est lui que liront les autres outils.

```bash
cd ~/memo-bash
chmod +x outils/sante.sh
./outils/sante.sh; echo "code : $?"
./outils/sante.sh 0 1000; echo "code : $?"
MEMO_URL=http://127.0.0.1:9 ./outils/sante.sh; echo "code : $?"
```
