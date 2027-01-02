## La mission

La directrice de la Clinique Akwaba te confie un petit audit de son site de rendez-vous. Tu as l'autorisation écrite au chapitre 6, et tu connais déjà un problème : l'export public, que tu as fermé. **Il en reste quatre**, à trouver par toi-même.

## Comment s'y prendre

| Étape | La question |
|---|---|
| 1. **Cadre** | ai-je le droit de tester cette cible, aujourd'hui ? |
| 2. **Observer** | que répond le site, page par page, en-tête par en-tête ? |
| 3. **Constater** | quel est le problème, et quelle commande le **prouve** ? |
| 4. **Évaluer** | que peut en faire un attaquant, et quel impact pour les patients ? |
| 5. **Corriger** | quel est le plus petit changement qui règle la cause ? |
| 6. **Vérifier** | l'attaque échoue-t-elle maintenant, et le service marche-t-il ? |
| 7. **Rapporter** | que doit décider la directrice ? que doit faire le technicien ? |

## Un bon constat

- **un titre** qui dit le problème, pas l'outil ;
- **une preuve** que le client peut rejouer ;
- **une gravité** justifiée par l'impact chez **lui** ;
- **une correction** faisable.

Et il ne crée pas une nouvelle fuite : dans un rapport, un mot de passe, un jeton ou un nom de patient se **masque**. Les rapports circulent par courriel, s'impriment et s'archivent.

## Où chercher

Une application se trahit souvent par ce qu'elle ne fait pas : ne pas limiter, ne pas protéger, ne pas cacher. Relis les étapes de l'attaquant au chapitre 1, et demande-toi à chacune ce qui **aurait dû** l'arrêter. Puis regarde la configuration : tu audites avec l'accord du client, tu as le droit de la lire (on appelle cela un test en *boîte blanche*).
