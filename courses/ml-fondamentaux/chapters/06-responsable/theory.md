## Pourquoi expliquer un modèle

Un client refusé a le droit de savoir pourquoi, et un agent de crédit doit pouvoir justifier une décision. Un modèle qu'on ne sait pas expliquer est aussi un modèle dont on ne repère pas les erreurs : s'il s'appuie sur une variable absurde, personne ne le voit.

## L'importance par permutation

Une méthode simple, qui marche avec n'importe quel modèle : on **mélange au hasard** les valeurs d'une variable dans le jeu de test, et on mesure de combien le score baisse. Si l'AUC s'effondre, le modèle comptait beaucoup sur cette variable ; si elle ne bouge pas, la variable ne lui sert à rien.

Deux précautions de lecture :

- l'importance dit **ce que le modèle utilise**, pas ce qui **cause** le défaut. Une variable peut compter parce qu'elle est liée à une autre ;
- deux variables très liées se partagent l'importance : mélanger l'une, l'autre compense.

Pour expliquer une décision **individuelle** (pourquoi ce client-là ?), on utilise des méthodes comme SHAP. Pour une régression logistique, les coefficients donnent déjà le sens de chaque effet.

## L'équité

Un modèle apprend les régularités des données, y compris les **biais** du passé : si un groupe a moins obtenu de prêts, ou a été mal enregistré, le modèle le reproduit.

Retirer la variable sensible ne suffit pas. Chez Kori, le modèle ne lit pas le sexe, mais le **secteur d'activité** y est lié : 93 % des emprunteurs de la restauration sont des femmes, 90 % de ceux du transport des hommes. Une variable liée à une variable sensible s'appelle une **variable indirecte** (*proxy*) : par elle, le sexe peut revenir dans les décisions.

La seule façon de savoir, c'est de **mesurer**, groupe par groupe :

- **le taux d'accord** par groupe : les femmes et les hommes obtiennent-ils leur prêt aussi souvent ?
- **le ratio** entre le plus petit et le plus grand taux d'accord. Une règle pratique, venue du droit du travail américain, la **règle des quatre cinquièmes** : sous 0,8, l'écart doit être examiné et justifié.
- **le taux de défaut** par groupe, à côté : un écart de taux d'accord peut refléter un écart réel de risque, ou un biais. Il faut les deux chiffres pour en discuter.

Il n'existe pas de définition unique de l'équité, et plusieurs sont incompatibles entre elles. Le choix est une décision de l'entreprise, à documenter, pas un réglage technique.

## Les données personnelles

Les données des emprunteurs sont des **données personnelles**. En Côte d'Ivoire, la loi n° 2013-450 les protège (l'autorité de contrôle est l'ARTCI) ; en Europe, c'est le RGPD. Les principes sont proches :

- ne collecter que ce qui est nécessaire au but annoncé (la **minimisation**) ;
- protéger l'accès aux données, et ne pas les garder indéfiniment ;
- pour une décision automatisée qui touche une personne, pouvoir l'expliquer, et permettre un recours humain.

Les données sensibles (santé, origine, religion, opinions…) demandent encore plus de précautions. En Europe, l'**AI Act** classe le crédit parmi les usages d'IA « à haut risque » : documentation, contrôle humain et suivi y sont obligatoires.

## La fiche du modèle

Tout cela se consigne dans une **fiche de modèle** (*model card*) : à quoi sert le modèle, sur quelles données il a appris, ses performances, son seuil, son équité mesurée, et ses limites. C'est le livrable du projet final.
