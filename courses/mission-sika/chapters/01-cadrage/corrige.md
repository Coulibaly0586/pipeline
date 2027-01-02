## La démarche

Avant tout modèle : les données figées (empreintes, commit), puis un cadrage chiffré. C'est lui qui a décidé de la métrique (la PR-AUC, pas l'exactitude) et du principe du seuil (le coût des erreurs), et c'est lui qu'on relira au moment de choisir entre deux modèles.

## Les données

```bash
cd ~/sika/donnees
sha256sum *.csv > SHA256SUMS
sha256sum -c SHA256SUMS
cd ~/sika
git add donnees && git commit -m "Données de Sika et leurs empreintes"

# Explorer sans pandas
awk -F, 'NR > 1 { n++; f += $NF } END { printf "%d transactions, %.2f %% de fraudes\n", n, 100 * f / n }' donnees/transactions.csv
awk -F, 'NR > 1 && $NF == 1 { n++; m += $6 } END { printf "%d fraudes, montant moyen %d F CFA\n", n, m / n }' donnees/transactions.csv
awk -F, 'NR > 1 { print $4 }' donnees/transactions.csv | sort | uniq -c
```

```text
30000 transactions, 1.48 % de fraudes
443 fraudes, montant moyen 27981 F CFA
```

## Un cadrage qui tient la route

```markdown
## Problème
Bloquer automatiquement, au moment de la transaction, celles qui ont de fortes chances d'être des fraudes.
La plateforme de paiement appelle le modèle avant d'exécuter chaque transaction ; il répond « bloquer » ou « laisser ».
Aujourd'hui, l'équipe fraude traite les réclamations après coup : l'argent est déjà parti.

## Données
- transactions.csv : 30 000 transactions étiquetées, 443 fraudes, soit 1,5 % (1,48 %).
- evaluation.csv : 8 000 transactions mises de côté, pour comparer les modèles sur les mêmes données.
- Des lots sans étiquette (une journée ordinaire, une campagne d'hameçonnage) et leurs issues, connues plus tard.
- Colonnes utiles : heure, type, canal, ville, montant, ancienneté du compte, transactions des 24 dernières heures,
  nouveau bénéficiaire, ratio au montant habituel. Aucune donnée personnelle (ni nom ni numéro).

## Métrique
- Pour comparer deux modèles : la PR-AUC (aire sous la courbe précision-rappel). Au hasard, elle vaut le taux de fraude (0,015).
- En production : le rappel (la part des fraudes bloquées) et le taux de blocage.
- Pas l'exactitude : un modèle qui ne bloque jamais rien a 98,5 % d'exactitude et n'arrête aucune fraude.

## Coût des erreurs
- Une fraude laissée passer : son montant (28 000 F CFA en moyenne).
- Une transaction honnête bloquée : 5 000 F CFA (appel au service client, déblocage, risque de perdre le client).
- L'équipe ne traite pas plus de 5 % de transactions bloquées : le seuil minimise le coût total sous cette limite.

## Risques
- Les fraudes ne sont connues qu'après la réclamation du client (étiquettes en retard) : la vraie performance se mesure avec des jours de décalage, il faut journaliser chaque décision.
- Les fraudeurs changent de méthode : un modèle entraîné sur l'historique rate une nouvelle campagne, il faut surveiller le rappel et savoir réentraîner.
- Trop de blocages à tort : des clients honnêtes partent, et le service client est débordé.
- Un modèle moins bon mis en production par erreur : une barrière automatique compare chaque candidat au champion.
```

## Les erreurs fréquentes

- **Retenir l'exactitude.** Elle récompense le modèle qui ne fait rien. La PR-AUC et le rappel, si.
- **Oublier le coût d'un blocage à tort.** Un modèle qui bloque tout arrête toutes les fraudes… et ruine le service client.
- **Ne pas figer les données.** Sans empreinte, impossible de prouver plus tard sur quoi un modèle a été entraîné.
- **Des risques sans conséquence** (« la qualité des données ») : on ne sait pas quoi surveiller.
