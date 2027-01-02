---
title: Le retour arrière, le runbook et la fiche du modèle
points: 40
checks:
  - name: "retour_arriere.sh fait l'aller-retour entre champion et precedent, et l'API suit"
    run: |-
      c() { curl -s 'http://127.0.0.1:5010/api/2.0/mlflow/registered-models/alias?name=risque-credit&alias=champion' | python3 -c "import json, sys; print(json.load(sys.stdin)['model_version']['version'])"; }; s() { curl -s http://127.0.0.1:8010/sante | python3 -c "import json, sys; print(json.load(sys.stdin)['version'])"; }; [ -x retour_arriere.sh ] || { echo "retour_arriere.sh absent ou non exécutable"; exit 0; }; a=$(c); ./retour_arriere.sh > /dev/null 2>&1; b=$(c); sb=$(s); ./retour_arriere.sh > /dev/null 2>&1; z=$(c); sz=$(s); [ "$a" != "$b" ] && [ "$sb" = "$b" ] && [ "$z" = "$a" ] && [ "$sz" = "$a" ] && echo "aller-retour" || echo "avant v$a, après un retour v$b (API v$sb), après deux v$z (API v$sz)"
    expect:
      equals: "aller-retour"
  - name: "Le retour arrière ne redémarre pas l'API"
    run: |-
      avant=$(docker inspect -f '{{.State.StartedAt}}' "$(docker compose ps -q api)"); ./retour_arriere.sh > /dev/null 2>&1; ./retour_arriere.sh > /dev/null 2>&1; apres=$(docker inspect -f '{{.State.StartedAt}}' "$(docker compose ps -q api)"); [ "$avant" = "$apres" ] && echo "à chaud" || echo "l'API a redémarré"
    expect:
      equals: "à chaud"
  - name: "RUNBOOK.md explique la dérive, le réentraînement et le retour arrière, avec les bons scripts"
    run: |-
      n=0; for s in derive.py reentrainer.sh retour_arriere.sh; do grep -q "$s" RUNBOOK.md && n=$((n + 1)); done; echo "$n scripts, $(grep -ciE '^#+ .*dérive' RUNBOOK.md) section dérive, $(grep -ciE '^#+ .*retour arrière' RUNBOOK.md) section retour arrière"
    expect:
      matches: '^3 scripts, [1-9][0-9]* section dérive, [1-9][0-9]* section retour arrière$'
  - name: "FICHE_MODELE.md : usage, données, performance (chiffrée), équité, limites"
    run: |-
      n=0; for s in usage 'donn[ée]es' performance '[ée]quit[ée]' limites; do grep -qiE "^#+ .*$s" FICHE_MODELE.md && n=$((n + 1)); done; echo "$n sections, $(grep -cE '0[,.][0-9]{2}' FICHE_MODELE.md) lignes chiffrées"
    expect:
      matches: '^5 sections, [1-9][0-9]* lignes chiffrées$'
hints:
  - "Après un premier retour, « precedent » doit désigner l'ancien champion : sinon le second appel ne revient pas."
  - "L'alias se lit avec GET /api/2.0/mlflow/registered-models/alias?name=risque-credit&alias=precedent."
  - "Les titres de section commencent par # : « ## Dérive des données », « ## Retour arrière »."
  - "La fiche du modèle : des titres « ## Usage prévu », « ## Données », « ## Performance », « ## Équité », « ## Limites », et les AUC mesurées par promouvoir.py."
---

Écris `retour_arriere.sh`, `RUNBOOK.md` et `FICHE_MODELE.md` selon le cahier des charges. Essaie le retour arrière pour de bon :

```bash
cd ~/kori
./retour_arriere.sh      # l'ancien modèle est servi
./retour_arriere.sh      # le nouveau revient
```

Une minute, aucun déploiement : la promesse faite à la direction des risques est tenue.
