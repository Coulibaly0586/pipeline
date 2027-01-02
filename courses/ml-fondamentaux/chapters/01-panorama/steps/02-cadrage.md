---
title: Cadrer le projet
points: 40
checks:
  - name: "cadrage.yaml : le projet de Kori est une classification supervisée, la cible est defaut, une ligne est un prêt"
    run: |-
      ./py -c "import yaml; c = yaml.safe_load(open('cadrage.yaml')); print(c['apprentissage'], c['probleme'], c['cible'], c['une_ligne_est'])"
    expect:
      equals: "supervise classification defaut pret"
  - name: "Les trois autres projets sont bien classés"
    run: |-
      ./py -c "import yaml; e = yaml.safe_load(open('cadrage.yaml'))['autres_projets']; print(e['prevoir_le_montant_rembourse'], e['grouper_les_clients_en_profils'], e['reperer_une_fraude_connue'])"
    expect:
      equals: "regression clustering classification"
  - name: "La décision que le modèle aide à prendre est écrite"
    run: |-
      ./py -c "import yaml; print(len(str(yaml.safe_load(open('cadrage.yaml'))['decision'])) > 20)"
    expect:
      equals: "True"
hints:
  - "Les valeurs sont sans accent et en minuscules : supervise, classification, regression, clustering."
  - "« Grouper les clients en profils » : on ne connaît pas de bonne réponse à l'avance, c'est du non supervisé."
  - "Le montant remboursé est un nombre : c'est une régression, même si le projet parle de prêts."
---

Avant d'écrire une ligne de modèle, on **cadre** : que prédit-on, à partir de quoi, et pour quelle décision ? Écris tes réponses dans `cadrage.yaml`, à la racine de `~/ml-bases`.

```yaml
# Le projet de Kori : au moment d'une demande, estimer le risque que le prêt ne soit pas remboursé
decision: "…"              # en une phrase : quelle décision le modèle aide-t-il à prendre, et qui la prend ?
apprentissage: …           # supervise, non_supervise ou renforcement
probleme: …                # classification, regression ou clustering
cible: …                   # le nom de la colonne à prédire
une_ligne_est: …           # pret, client ou agence

# Trois autres idées de la direction : quel type de problème, pour chacune ?
autres_projets:
  prevoir_le_montant_rembourse: …        # classification, regression ou clustering
  grouper_les_clients_en_profils: …
  reperer_une_fraude_connue: …           # on a l'historique des fraudes passées
```

Remplace chaque `…`. Aide-toi de la théorie : y a-t-il une réponse connue pour les exemples passés ? Est-elle une catégorie ou un nombre ?

> Le cadrage se fait **avec** le métier. Ici, la direction des risques de Kori ; ailleurs, le service client, la logistique, la médecine. Un modèle techniquement parfait qui répond à une question que personne ne se pose ne sert à rien.
