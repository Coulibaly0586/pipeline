## Un seul point d'entrée

Sept outils, sept commandes : personne ne les lancera toutes à la main avant chaque commit. On les réunit dans **un script** qui :

- lance chaque contrôle, dans l'ordre du moins cher au plus cher (secrets en une seconde, scan d'image en une minute) ;
- affiche clairement ce qui passe et ce qui casse ;
- renvoie **0** si tout est vert, **1** sinon : c'est ce code que la CI lit.

Le même script tourne sur ton poste et dans la CI : pas de surprise du type « ça passait chez moi ».

## Barrières et tableau de bord

| | Barrière (bloque) | Tableau de bord (informe) |
|---|---|---|
| Secrets | toute nouvelle fuite | |
| Dépendances | HIGH, CRITICAL | MEDIUM, LOW |
| Code | toute règle de l'équipe | règles « avertissement » |
| Configuration | HIGH, CRITICAL | le reste |
| Image | CRITICAL corrigeables | HIGH, failles sans correctif |

Une barrière trop stricte se fait contourner ; une barrière trop lâche ne sert à rien. On commence avec peu de règles **toujours respectées**, puis on resserre.

## Et ensuite

- **En CI** : le cours **CI/CD GitHub Actions** lance ce script à chaque pull request, et bloque la fusion s'il échoue.
- **En continu** : Dependabot propose les montées de version, le scan d'image se relance chaque nuit sur les images en production.
- **Plus loin** : tests dynamiques (DAST, par exemple OWASP ZAP), sécurité des API, détection à l'exécution (Falco).

> 💡 Un pipeline de sécurité vert ne prouve pas l'absence de faille : il prouve l'absence des failles **que tu sais détecter**. C'est déjà énorme, et ça s'améliore règle après règle.
