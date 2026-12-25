## Le DevSecOps

Le DevOps a accéléré les mises en production : plusieurs par jour. Une revue de sécurité manuelle avant chaque version ne suit plus. Le **DevSecOps** intègre la sécurité **dans la chaîne elle-même** : des contrôles automatiques à chaque commit, qui bloquent ce qui est dangereux et laissent passer le reste.

## Shift left

Plus une faille est découverte tard, plus elle coûte cher :

| Découverte | Coût |
|---|---|
| dans l'éditeur, au commit | quelques minutes |
| dans la CI | une correction et un nouveau build |
| en production | incident, correctif en urgence, peut-être une fuite de données |

« Shift left » : déplacer les contrôles **vers la gauche** de la chaîne, au plus près du développeur.

## Le pipeline DevSecOps (OWASP)

Le guide DevSecOps de l'OWASP recommande de commencer par ces contrôles, ceux que tu vas mettre en place :

| Étape | Question | Outil du cours | Chapitre |
|---|---|---|---|
| **Secrets** | un mot de passe ou un jeton traîne-t-il dans le dépôt ? | Gitleaks | 2 |
| **SCA** (analyse de composition) | mes dépendances ont-elles des failles connues ? | Trivy | 3 |
| **SAST** (analyse statique) | mon code contient-il des motifs dangereux ? | Semgrep | 4 |
| **IaC et configuration** | Dockerfile et Compose sont-ils bien configurés ? | Hadolint, Trivy, Semgrep | 5 |
| **Images** | l'image contient-elle des paquets vulnérables ? | Trivy | 6 |
| **Chaîne d'approvisionnement** | sait-on ce qu'il y a dedans, et d'où ça vient ? | Syft (SBOM), Cosign | 7 |

Viennent ensuite les tests dynamiques (DAST), la sécurité des API et la protection à l'exécution.

## La cible : Vigie

**Vigie** est une petite API de surveillance de sites, en Python, **volontairement vulnérable** : un jeton dans l'historique Git, des dépendances obsolètes, des injections, un Dockerfile et un Compose mal configurés. Chaque chapitre trouve une catégorie de failles **avec un outil automatique**, puis la corrige.

> ⚠️ Vigie ne doit jamais être exposée sur un réseau. Le jeton présent dans son historique est **factice**.
