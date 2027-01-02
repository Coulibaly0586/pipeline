## Trois mots à ne plus confondre

| Mot | Définition | Chez Akwaba |
|---|---|---|
| **Vulnérabilité** | une faiblesse | un mot de passe facile à deviner, sans limite d'essais |
| **Menace** | ce qui peut l'exploiter | un robot qui essaie des mots de passe |
| **Risque** | la probabilité que cela arrive, combinée aux conséquences | le vol des dossiers de 1 200 patients |

Une vulnérabilité sans menace, ou sans conséquence, est un petit risque. La fenêtre du dixième étage ne ferme pas à clé : c'est une faiblesse, pas une urgence.

## Évaluer

Une méthode simple et très répandue : deux notes de 1 à 4, et leur produit, la **criticité**.

| Note | Vraisemblance | Impact |
|---|---|---|
| 1 | presque jamais | une gêne |
| 2 | possible, pas attendu | une journée perturbée |
| 3 | probable dans l'année | service arrêté, ou plainte de patients |
| 4 | déjà arrivé, ou facile et visible de tous | vie, loi ou survie de la clinique en jeu |

Ces notes ne sont **pas des mesures**. Deux personnes sérieuses peuvent différer d'un point. Leur intérêt est de forcer la discussion, de comparer, et de garder une trace de la décision. Des méthodes plus complètes existent, comme **EBIOS RM** de l'ANSSI (l'agence française), étudiée dans le cours de gouvernance.

## Traiter

| Choix | Sens | Exemple |
|---|---|---|
| **réduire** | agir sur la vraisemblance ou l'impact | limiter les essais de mot de passe |
| **transférer** | partager les conséquences | une assurance, un hébergeur spécialisé |
| **éviter** | renoncer à l'activité | supprimer l'export que personne n'utilise |
| **accepter** | vivre avec, en connaissance de cause | l'écran de la salle d'attente en panne |

Accepter est une décision normale, à condition qu'elle soit **écrite** et prise par quelqu'un qui en a le pouvoir. Ce qui reste après traitement s'appelle le **risque résiduel**.

## Les vulnérabilités connues

- **CVE** : un identifiant unique pour une faille publiée, comme `CVE-2021-44228` (Log4Shell).
- **CVSS** : une note de gravité, de 0 à 10. Faible jusqu'à 3,9, moyenne jusqu'à 6,9, élevée jusqu'à 8,9, critique à partir de 9.
- **EPSS** : la probabilité estimée qu'une faille soit exploitée dans les 30 jours.
- **KEV** : le catalogue américain (CISA) des failles dont l'exploitation est **avérée**.

Le CVSS de base décrit la gravité **de la faille**, pas ton risque : il ignore si la machine est exposée, ce qu'elle contient, et si quelqu'un exploite réellement la faille. Une équipe ne corrige jamais tout d'un coup ; trier seulement par CVSS fait passer des serveurs de test avant des portes grandes ouvertes.
