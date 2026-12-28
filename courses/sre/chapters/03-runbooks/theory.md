## À 3 h du matin

La personne réveillée n'a pas forcément écrit Mémo, ni vu l'alerte depuis six mois. Elle doit pourtant comprendre en une minute **ce qui se passe** et **par quoi commencer**. C'est le rôle des **annotations** de l'alerte, et du **runbook** (la fiche d'intervention) vers lequel elles pointent.

```yaml
annotations:
  summary: "Plus de 5 % des requêtes de Mémo échouent"            # le titre de la notification
  description: "{{ $value | humanizePercentage }} d'erreurs sur 1 minute."   # le détail, avec la valeur
  runbook_url: "runbooks/memo-erreurs.md"                          # quoi faire
```

## Un bon runbook

| Section | Répond à |
|---|---|
| **Symptôme** | qu'est-ce que l'alerte mesure, exactement ? |
| **Impact** | qu'est-ce que les utilisateurs subissent ? est-ce grave ? |
| **Diagnostic** | quelles commandes, dans quel ordre, pour comprendre |
| **Remédiation** | comment **arrêter la douleur**, d'abord (retour arrière, redémarrage, bascule), puis réparer |
| **Escalade** | qui appeler si ça ne suffit pas, et au bout de combien de temps |

- Des **commandes à copier**, pas de la prose : on lit un runbook en situation de stress.
- **Arrêter la douleur avant de comprendre** : on cherche la cause racine après, au calme (chapitre 5).
- Le runbook vit **avec le code** (dans le dépôt), et se corrige après chaque incident où il a manqué quelque chose.

> 💡 Un runbook dont toutes les étapes sont sûres et répétitives est un candidat à l'**automatisation** : un script, puis une remédiation automatique. C'est la lutte contre le **toil**, le travail manuel répétitif qui grandit avec le service.
