## Un projet de ML, de A à Z

Cette mise en situation reprend tout ce que tu as vu dans les cours **Fondamentaux du ML** et **MLOps**, mais cette fois sans personne pour te dire quel fichier écrire : tu pars d'une feuille blanche, comme dans une vraie équipe. Garde sous la main cette liste de contrôle : c'est la colonne vertébrale de n'importe quel projet de machine learning en production, et celle de la mission.

| Phase | Les questions à se poser | Ce qu'on livre | Jalon |
|---|---|---|---|
| **1. Cadrer** | Quelle décision le modèle prend-il ? Comment sait-on qu'il est bon ? Que coûte une erreur, dans chaque sens ? Que fait-on aujourd'hui sans modèle ? | un cadrage d'une page | 1 |
| **2. Les données** | D'où viennent-elles ? Sont-elles fiables, complètes ? Y a-t-il une fuite de la cible ? Quelle version a servi ? | des données versionnées, avec leurs empreintes | 1 |
| **3. Le modèle** | L'entraînement est-il reproductible ? Chaque essai est-il tracé ? Bat-on une base simple ? | un registre de modèles, un champion | 2 |
| **4. La décision** | À partir de quel score agit-on ? Combien d'erreurs l'équipe peut-elle absorber ? | un seuil chiffré, justifié par le coût | 2 |
| **5. Le service** | Comment la plateforme appelle-t-elle le modèle ? Que fait-on d'une entrée absurde ? Garde-t-on une trace de chaque décision ? | une API, un journal | 3 |
| **6. La surveillance** | Comment sait-on que le service va bien ? Et que le modèle va bien, ce qui est une autre question ? | des métriques, des alertes | 3 |
| **7. L'industrialisation** | Qu'est-ce qui empêche un modèle moins bon d'arriver en production ? | des tests, une barrière, une CI | 4 |
| **8. La production** | Que fait-on quand le monde change ? Comment réentraîne-t-on ? Comment revient-on en arrière ? | la vraie performance mesurée, un réentraînement | 5 |
| **9. Transmettre** | L'équipe peut-elle exploiter sans toi ? Sait-on ce que le modèle ne sait pas faire ? | un runbook, une fiche modèle, un compte rendu | 6 |

Un projet qui saute une ligne de ce tableau finit presque toujours par le payer : un modèle brillant en notebook qu'on ne sait pas réentraîner, un seuil à 0,5 « parce que c'est le défaut », une dérive que personne ne voit pendant trois mois.

## Cadrer, c'est décider comment on jugera

Le cadrage tient en une page et répond à cinq questions.

- **Le problème** : la décision prise, par qui, à quel moment. Ici : bloquer ou laisser passer une transaction, automatiquement, avant qu'elle parte.
- **Les données** : ce qu'on a, combien, et surtout la **proportion de fraudes**. Elle change tout le reste.
- **La métrique** : comment on compare deux modèles. Avec 1 à 2 % de fraudes, l'**exactitude** (la part de bonnes réponses) ne veut rien dire : un modèle qui ne bloque jamais rien a 98,5 % d'exactitude, et n'arrête aucune fraude. On lui préfère la **PR-AUC** (l'aire sous la courbe précision-rappel) : au hasard, elle vaut le taux de fraude ; parfaite, elle vaut 1. En production, on suit aussi le **rappel** : la part des fraudes effectivement bloquées.
- **Le coût des erreurs** : une fraude laissée passer (un faux négatif) et un client honnête bloqué (un faux positif) ne coûtent pas la même chose. C'est ce qui fixera le seuil au jalon 2.
- **Les risques** : ce qui peut mal tourner, avec sa conséquence. Des étiquettes en retard (on n'apprend qu'une transaction était frauduleuse que quand le client se plaint), des fraudeurs qui changent de méthode, des clients bloqués à tort qui partent…

## Les étiquettes arrivent en retard

Dans la fraude, comme dans le crédit, la vérité arrive **après** la décision : une fraude n'est connue que quand la victime appelle, parfois des jours plus tard. C'est ce qu'on appelle des **étiquettes différées**. Conséquence directe : en production, on ne peut pas mesurer la performance du modèle en temps réel. Il faut un journal des décisions, et un rapprochement avec les issues, quand elles arrivent. Écris-le dès le cadrage : c'est l'architecture de la surveillance qui en dépend.
