---
title: Une mise à jour urgente, en pleine journée
points: 50
imprevu: true
checks:
  - name: "Mémo affiche la version 2.1.0"
    run: |-
      curl -s http://127.0.0.1:8095/sante | python3 -c "import json, sys; print(json.load(sys.stdin)['version'])"
    expect:
      equals: "2.1.0"
  - name: "Les mises à jour gardent toujours un pod prêt (maxUnavailable 0) et laissent l'ancien finir (preStop)"
    run: |-
      kubectl --context kind-noteo -n noteo get deployment memo -o jsonpath='{.spec.strategy.rollingUpdate.maxUnavailable} {.spec.template.spec.containers[0].lifecycle.preStop}' | python3 -c "import sys; v = sys.stdin.read(); print('oui' if v.startswith('0 ') and 'sleep' in v else v)"
    expect:
      equals: "oui"
  - name: "La mesure pendant la mise à jour : au moins 100 requêtes, toutes réussies"
    run: |-
      python3 -c "c = [l.strip() for l in open('livrables/mesure-mise-a-jour.txt') if l.strip()]; e = [x for x in c if x != '200']; print('zéro erreur' if len(c) >= 100 and not e else f'{len(c)} requêtes, {len(e)} erreurs')"
    expect:
      equals: "zéro erreur"
  - name: "Le changement est passé par Git : Argo CD a déployé le dernier commit du dépôt"
    run: |-
      [ "$(kubectl --context kind-noteo -n argocd get application memo -o jsonpath='{.status.sync.revision}')" = "$(git -C depot rev-parse HEAD)" ] && echo "à jour"
    expect:
      equals: "à jour"
  - name: "Aucune note perdue pendant la mise à jour"
    run: |-
      curl -s http://127.0.0.1:8095/notes | python3 -c "import json, sys; print(len(json.load(sys.stdin)) == len(json.load(open('livrables/notes-export.json'))))"
    expect:
      equals: "True"
hints:
  - "La version affichée vient de la variable MEMO_VERSION : elle se règle dans le chart, donc dans Git."
  - "Argo CD relit le dépôt toutes les 3 minutes ; pour ne pas attendre : kubectl annotate application memo argocd.argoproj.io/refresh=normal --overwrite"
  - "Des erreurs dans ta mesure alors que le preStop est en place ? Était-il déjà dans l'ancien pod, celui qui s'est arrêté ?"
---

> **Camille, 14 h 12 :** « Le support croule sous les tickets : les clients veulent voir la version **2.1.0** qui s'affiche dans l'application, c'est celle qu'on leur a annoncée. Tu peux la passer **maintenant** ? On est en pleine journée : **zéro erreur** pour les utilisateurs, s'il te plaît. Et je veux le chiffre. »

L'urgence ne change pas les règles : la mise à jour passe **par Git**, et tu **mesures** ce que voient les utilisateurs.

Avant de toucher à la version, assure-toi que le chart ne coupera pas le service (la théorie : `maxUnavailable`, `preStop`). Puis, pendant la mise à jour vers la 2.1.0, un client interroge Mémo en continu et note chaque code de réponse dans `livrables/mesure-mise-a-jour.txt` :

```bash
cd ~/noteo
for i in $(seq 1 300); do
  curl -s -o /dev/null -m 2 -w '%{http_code}\n' http://127.0.0.1:8095/sante
  sleep 0.2
done > livrables/mesure-mise-a-jour.txt &
# … ton commit et ton push de la 2.1.0 ici, puis on attend la fin de la mesure :
wait
sort livrables/mesure-mise-a-jour.txt | uniq -c
```

La mesure doit couvrir **toute** la mise à jour : lance-la avant le push, et vérifie avec `kubectl get pods -w` (dans un autre terminal) que le changement de pod a bien eu lieu pendant qu'elle tournait.
