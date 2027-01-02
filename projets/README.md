# Projets fil rouge

Le code de départ des projets construits pas à pas dans les cours.

| Projet | Cours | Contenu |
|---|---|---|
| [`nourri-depart/`](nourri-depart/) | Docker - préparation DCA | Next.js + Strapi V5, **sans aucun fichier Docker** : tu les écris toi-même, chapitre après chapitre |
| [`linux-serveur/`](linux-serveur/) | Linux pour le DevOps | Mémo, une API de notes en Python sans dépendance, à administrer de A à Z |
| [`devsecops-vigie/`](devsecops-vigie/) | DevSecOps | Vigie, une API **volontairement vulnérable** à sécuriser faille par faille |
| [`cicd-memo/`](cicd-memo/) | CI/CD GitHub Actions | Mémo avec ses tests et son Dockerfile, pour construire un pipeline complet |
| [`obs-memo/`](obs-memo/) | Observabilité | Mémo avec des métriques Prometheus, des logs JSON et un mode chaos pour tester les alertes |
| [`ml-bases-kori/`](ml-bases-kori/) | Fondamentaux du ML | L'export brut (synthétique) des prêts d'une microfinance, avec doublons, trous, une faute de saisie et une fuite, pour un premier modèle |
| [`mlops-kori/`](mlops-kori/) | MLOps | Le notebook d'une data scientist et les données (synthétiques) d'une microfinance, pour mettre un modèle de risque de crédit en production |

Récupérer seulement ce dossier sur ta VM (sans télécharger tout le dépôt) :

```bash
git clone --depth 1 --filter=blob:none --sparse https://github.com/Coulibaly0586/pipeline.git /tmp/pipeline
git -C /tmp/pipeline sparse-checkout set projets/nourri-depart
cp -r /tmp/pipeline/projets/nourri-depart ~/nourri && rm -rf /tmp/pipeline
```
