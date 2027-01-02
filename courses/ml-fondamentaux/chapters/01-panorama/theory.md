## IA, machine learning, deep learning : qui contient quoi ?

Ces mots sont souvent employés l'un pour l'autre. Ils s'emboîtent :

| Terme | Idée | Exemple |
|---|---|---|
| **Intelligence artificielle** (IA) | faire réaliser par une machine une tâche qu'on croyait réservée à l'humain | un programme d'échecs, un assistant vocal |
| **Machine learning** (apprentissage automatique) | l'IA qui **apprend à partir d'exemples**, au lieu de suivre des règles écrites à la main | prédire le risque d'un prêt à partir de 4 000 prêts passés |
| **Deep learning** (apprentissage profond) | le machine learning avec des **réseaux de neurones** à nombreuses couches | reconnaître un visage, transcrire la parole |
| **IA générative** | des modèles qui **produisent** du texte, des images, du son | ChatGPT, Claude, les générateurs d'images |

La différence essentielle est entre les deux premières lignes. Un programme classique applique des **règles** écrites par un humain (« refuser si la mensualité dépasse 40 % du revenu »). Un modèle de machine learning **déduit lui-même** ses règles à partir d'exemples dont on connaît la réponse. Il fait mieux quand les règles sont trop nombreuses ou trop floues pour être écrites, et moins bien quand les exemples sont rares ou trompeurs.

## Une histoire en dix dates

- **1950** : Alan Turing publie *Computing Machinery and Intelligence* et propose le « jeu de l'imitation » : une machine pense-t-elle si on ne la distingue pas d'un humain en conversation ?
- **1956** : la conférence de Dartmouth (John McCarthy, Marvin Minsky et d'autres) donne son nom à l'**intelligence artificielle**.
- **1958** : Frank Rosenblatt présente le **perceptron**, le premier neurone artificiel qui apprend. En 1959, Arthur Samuel popularise l'expression *machine learning* avec un programme de jeu de dames qui progresse en jouant.
- **Années 1970 et fin des années 1980** : deux **hivers de l'IA**. Les promesses ne sont pas tenues, les financements s'arrêtent. Entre les deux, les **systèmes experts** (des milliers de règles écrites à la main) ont leur heure de gloire, puis montrent leurs limites. En 1986, la **rétropropagation** (Rumelhart, Hinton, Williams) permet d'entraîner des réseaux à plusieurs couches.
- **1997** : Deep Blue, d'IBM, bat Garry Kasparov aux échecs, surtout grâce à la puissance de calcul.
- **Années 1990 et 2000** : le machine learning **statistique** s'impose en entreprise : régression logistique, arbres de décision, forêts aléatoires, *boosting*. C'est encore ce qui tourne derrière la plupart des scores de crédit, et ce que tu vas utiliser.
- **2012** : AlexNet, un réseau profond entraîné sur des cartes graphiques (GPU), écrase la compétition de reconnaissance d'images ImageNet. C'est le début de l'ère du **deep learning**.
- **2016** : AlphaGo bat Lee Sedol au jeu de go, réputé trop complexe pour une machine.
- **2017** : l'article *Attention Is All You Need* présente le **transformer**, l'architecture de tous les grands modèles de langage actuels.
- **2022** : ChatGPT met l'**IA générative** entre les mains de tout le monde.

Et le MLOps ? En 2015, des ingénieurs de Google publient *Hidden Technical Debt in Machine Learning Systems* : dans un système de machine learning réel, le code du modèle n'est qu'une petite boîte au milieu de tout le reste (collecte et vérification des données, déploiement, surveillance). Le mot **MLOps** s'impose quelques années plus tard pour désigner ce « reste ».

## Trois façons d'apprendre

| Apprentissage | On donne au modèle | Il apprend à | Exemple chez Kori |
|---|---|---|---|
| **supervisé** | des exemples **avec la réponse** | prédire la réponse pour un nouveau cas | ce prêt sera-t-il remboursé ? |
| **non supervisé** | des exemples **sans réponse** | trouver des groupes, des structures | regrouper les clients en profils semblables |
| **par renforcement** | un environnement, et des récompenses | agir pour maximiser la récompense | (rare en finance ; AlphaGo, la robotique) |

En apprentissage supervisé, deux cas :

- la **classification** : la réponse est une catégorie (remboursé ou non, fraude ou non) ;
- la **régression** : la réponse est un nombre (le montant qui sera remboursé, le chiffre d'affaires du mois prochain).

Le vocabulaire : chaque ligne est un **exemple** (ici un prêt), chaque colonne qui sert à prédire est une **variable** (*feature*), et la colonne à prédire est la **cible** (*target*, ici `defaut`).

## Les métiers de la donnée

| Métier | Son travail |
|---|---|
| **data analyst** | répondre à des questions avec les données : tableaux de bord, études |
| **data engineer** | construire les tuyaux : collecter, stocker, transformer les données de façon fiable |
| **data scientist** | explorer, construire et évaluer des modèles |
| **ML engineer** | transformer un modèle en logiciel solide et performant |
| **ingénieur MLOps** | industrialiser le cycle de vie des modèles : entraînement reproductible, déploiement, surveillance, réentraînement |

Les frontières sont floues d'une entreprise à l'autre. Mais un ingénieur MLOps qui ne comprend pas comment un modèle est construit et évalué ne peut ni le tester, ni le surveiller, ni dire quand il faut le réentraîner. C'est l'objet de ce cours ; le cours **MLOps** prend ensuite le relais.

## Le cycle de vie d'un projet

1. **Cadrer** : quelle décision le modèle doit-il aider à prendre ? Que prédit-on, pour qui, et comment saura-t-on qu'il est bon ?
2. **Explorer** les données.
3. **Préparer** : nettoyer, choisir les variables.
4. **Entraîner** et **évaluer**.
5. **Déployer** et **surveiller**, puis revenir au début quand le monde change.

La première étape est la plus souvent bâclée, et la plus coûteuse quand elle l'est : un modèle excellent qui répond à la mauvaise question ne sert à rien.

## Scripts et notebooks

Les data scientists travaillent souvent dans des **notebooks** Jupyter : idéal pour explorer, voir un graphique tout de suite, essayer. Ce cours utilise des **scripts** Python, lancés dans une image Docker : ils se relancent à l'identique, se vérifient automatiquement, et c'est sous cette forme qu'un modèle part en production.
