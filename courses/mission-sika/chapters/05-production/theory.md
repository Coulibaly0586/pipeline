## Le monde change, le modèle non

Un modèle de fraude apprend les méthodes **passées** des fraudeurs. Quand une nouvelle méthode apparaît, il ne la reconnaît pas : les transactions frauduleuses ressemblent à des transactions normales, et passent. C'est une **dérive conceptuelle** : le lien entre les entrées et la cible a changé. Les entrées, elles, peuvent à peine bouger : un peu plus de transactions le soir, un peu plus dans l'application. Un indicateur de dérive des données (le PSI du cours MLOps) la voit mal.

Le seul juge fiable, c'est la **vraie performance** : les décisions du journal, rapprochées des issues réelles quand elles arrivent (les réclamations). Ici, le rappel (la part des fraudes bloquées) sur un lot, comparé à l'exigence d'Awa : 45 % au moins.

## Réentraîner n'est pas « relancer le même script »

Quand l'alerte tombe, la tentation est de réentraîner le même modèle sur plus de données. Trois pièges :

- **évaluer sur les anciennes données** : le nouveau modèle doit être jugé sur des transactions **récentes** (`evaluation_recente.csv`), celles qui ressemblent à la production d'aujourd'hui. Sur les anciennes, il peut même paraître un peu moins bon, et ce n'est pas grave ;
- **garder l'algorithme par habitude** : une campagne qui frappe « dans l'application, le soir » est une **interaction** entre deux variables. Une régression logistique, qui additionne les effets, la capte mal ; un boosting d'arbres, si. Le meilleur modèle d'hier n'est pas forcément celui d'aujourd'hui : on remet les candidats en concurrence, et la barrière tranche ;
- **oublier le seuil** : un nouveau modèle distribue ses scores autrement. Garder l'ancien seuil, c'est bloquer trop, ou pas assez. On le recalcule, sur les mêmes données récentes.

Puis on recharge l'API (`/recharger`) : le nouveau champion et son seuil entrent en service sans redémarrer, et l'ancien reste disponible sous l'alias `precedent`.

## Le modèle ne fait pas tout

Même réentraîné, un modèle ne rattrapera pas toutes les fraudes d'une campagne qui imite si bien les clients. C'est une information importante pour Awa : le reste relève d'autres mesures (une confirmation par SMS pour les transactions du soir dans l'application, une campagne de prévention auprès des clients). Un bon compte rendu dit ce que le modèle fait, et ce qu'il ne fera pas.
