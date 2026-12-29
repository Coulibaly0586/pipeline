---
title: Tester les alertes
points: 40
checks:
  - name: "Les tests passent (promtool test rules)"
    run: |-
      docker compose exec -T prometheus promtool test rules /etc/prometheus/alertes-test.yml
    expect:
      contains: "SUCCESS"
  - name: "Les deux alertes sont testées"
    run: |-
      grep -q 'alertname: MemoIndisponible$' prometheus/alertes-test.yml && grep -q 'alertname: MemoNotesDisparues$' prometheus/alertes-test.yml && echo "les deux"
    expect:
      equals: "les deux"
  - name: "Le cas où rien ne doit sonner est testé aussi (exp_alerts: [])"
    run: |-
      grep -c 'exp_alerts: \[\]' prometheus/alertes-test.yml
    expect:
      gt: 0
hints:
  - "rule_files, dans le fichier de test, est relatif au fichier de test : alertes.yml, s'ils sont dans le même dossier."
  - "Les labels attendus d'une alerte : ses propres labels (severity), plus ceux de la série (job, instance)."
  - "Les annotations attendues doivent être exactement celles de la règle."
---

Écris `~/lumio/prometheus/alertes-test.yml`, avec au moins trois cas :

1. Mémo répond, puis plus du tout : `MemoIndisponible` se déclenche ;
2. le nombre de notes passe de 6 à 2 : `MemoNotesDisparues` se déclenche ;
3. le nombre de notes augmente : `MemoNotesDisparues` **ne se déclenche pas** (`exp_alerts: []`).

```bash
cd ~/lumio
docker compose exec prometheus promtool test rules /etc/prometheus/alertes-test.yml
```

Fais l'essai : casse volontairement une règle (un `>` au lieu de `<`), relance les tests, et regarde-les échouer. C'est la preuve qu'ils servent à quelque chose.
