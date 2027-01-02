---
title: Récupérer et figer les données
points: 40
checks:
  - name: "Les données de Sika sont là : 30 000 transactions dans donnees/transactions.csv"
    run: |-
      tail -n +2 donnees/transactions.csv | wc -l
    expect:
      equals: "30000"
  - name: "Les empreintes des 8 fichiers de données sont notées dans donnees/SHA256SUMS, et elles sont justes"
    run: |-
      (cd donnees && sha256sum -c --quiet SHA256SUMS > /dev/null 2>&1 && grep -c '\.csv$' SHA256SUMS) || echo "empreintes absentes ou fausses"
    expect:
      equals: "8"
  - name: "~/sika est un dépôt Git : les données et leurs empreintes y sont commitées"
    run: |-
      echo "$(git ls-files donnees | grep -c '\.csv$') $(git ls-files donnees/SHA256SUMS | wc -l)"
    expect:
      equals: "8 1"
hints:
  - "sha256sum donnees/*.csv écrit les chemins avec donnees/ : lance-le depuis le dossier donnees (cd donnees && sha256sum *.csv > SHA256SUMS) pour que sha256sum -c fonctionne depuis ce dossier."
  - "« 0 1 » ou « 0 0 » : git add donnees, puis git commit."
  - "Le taux de fraude, sans pandas : awk -F, 'NR > 1 { n++; f += $NF } END { printf \"%d transactions, %.2f %% de fraudes\\n\", n, 100 * f / n }' donnees/transactions.csv"
---

L'équipe fraude a extrait l'historique des transactions, et préparé les lots dont tu auras besoin plus tard. Récupère le projet dans `~/sika` :

```bash
mkdir -p ~/sika && cd ~/sika
git clone --depth 1 --filter=blob:none --sparse https://github.com/Coulibaly0586/pipeline.git /tmp/pipeline
git -C /tmp/pipeline sparse-checkout set projets/mission-sika
cp -r /tmp/pipeline/projets/mission-sika/donnees . 
mkdir -p outils && cp /tmp/pipeline/projets/mission-sika/envoyer_lot.py outils/
cp /tmp/pipeline/projets/mission-sika/README.md donnees/LISEZMOI.md
rm -rf /tmp/pipeline
git init -q
```

`donnees/LISEZMOI.md` décrit chaque fichier et chaque colonne : lis-le en entier avant d'aller plus loin.

À toi, maintenant :

1. **Fige les données** : note l'empreinte SHA-256 de chaque fichier CSV dans `donnees/SHA256SUMS`. Si un fichier change, même d'un octet, `sha256sum -c` le verra : c'est ce qui permettra de dire, dans six mois, sur quelles données exactement un modèle a été entraîné.
2. **Versionne** : commite les données et leurs empreintes dans le dépôt Git de `~/sika`. (3 Mo tiennent très bien dans Git ; au-delà de quelques centaines de Mo, c'est le travail de DVC, vu dans le cours MLOps.)
3. **Regarde les données**, sans rien modifier : combien de transactions, combien de fraudes, le montant moyen d'une fraude, les canaux. Tu en auras besoin pour le cadrage.

> Pas besoin d'installer quoi que ce soit pour explorer : `head`, `awk`, `sort | uniq -c` suffisent pour des comptages. L'environnement Python complet arrive au jalon 2, dans une image Docker.
