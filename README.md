# ▸ pipeline

[![CI/CD](https://github.com/Coulibaly0586/pipeline/actions/workflows/ci.yml/badge.svg)](https://github.com/Coulibaly0586/pipeline/actions/workflows/ci.yml)

**Apprends le DevOps en pratiquant.** Des cours écrits, 10 % de théorie, 90 % de pratique sur un projet fil rouge réel, des vérifications automatiques et un score à la fin.

> La plateforme est construite avec les technologies qu'elle enseigne : Docker, CI/CD, IaC, Kubernetes, observabilité, sécurité.

## Démarrer

### Tout dans Docker

```bash
cp .env.example .env
docker compose up --build
```

- Site : http://localhost:3000
- API (documentation interactive) : http://localhost:8000/docs

Modifier un fichier dans `courses/` ou `backend/app/` recharge l'API automatiquement.

### Développement du frontend (rechargement à chaud)

```bash
docker compose up db backend     # API + base dans Docker
cd frontend && npm install && npm run dev
```

### Backend sans Docker

```bash
cd backend
python -m venv .venv
.venv/Scripts/activate           # Windows (Linux/macOS : source .venv/bin/activate)
pip install -r requirements-dev.txt
python -m app.content.validate   # valide les cours
pytest                           # tests
uvicorn app.main:app --reload
```

## Les cours

| Ordre conseillé | Cours | Projet fil rouge |
|---|---|---|
| 1 | [Linux pour le DevOps](courses/linux-essentiels) (11 chapitres, dont un projet final) | Mémo sur un serveur : systemd, SSH, pare-feu, nginx |
| 2 | [Bash - scripter et automatiser](courses/bash) (7 chapitres, dont un projet final) | memo-ops : arguments et codes de sortie, boucles, fonctions, trap et verrous, jq, tests bats |
| 3 | [Git - versionner et collaborer](courses/git) (9 chapitres, dont un projet final) | L'historique de Mémo : branches, conflits, rebase, dépôt distant, versions |
| 4 | [Docker - préparation DCA](courses/docker-dca) (38 chapitres, dont un projet final) | Nourri : Next.js, Strapi, PostgreSQL, MinIO, Traefik |
| 5 | [Réseau pour le DevOps](courses/reseau) (7 chapitres, dont un projet final) | Mémo en réseau : deux réseaux, DNS CoreDNS, TCP capturé, proxy nginx, TLS avec sa propre AC, nftables |
| 6 | [Les fondamentaux de la cybersécurité](courses/cyber-fondamentaux) (7 chapitres, dont un projet final) | La Clinique Akwaba, dans un labo isolé : enquête dans les journaux, triade CIA, hameçonnage, MITRE ATT&CK, risques et priorités, cadre légal, puis un audit corrigé et son rapport |
| 7 | [Nginx - servir, répartir, protéger](courses/nginx) (6 chapitres, dont un projet final) | Mémo derrière nginx 1.30 : statique et gzip, trois instances réparties, limites et en-têtes, cache, journaux JSON, bascule bleu/vert |
| 8 | [Python pour le DevOps](courses/python-devops) (7 chapitres, dont un projet final) | memoctl : venv, requests, argparse, logging et essais, YAML, subprocess sans injection, exporteur Prometheus, pytest et ruff |
| 9 | [Les fondamentaux du machine learning](courses/ml-fondamentaux) (7 chapitres, dont un projet final) | Le premier modèle de Kori Microfinance : histoire de l'IA, exploration pandas, nettoyage et fuite de données, évaluation (AUC, seuil d'après le coût), validation croisée, équité |
| 10 | [PostgreSQL pour le DevOps](courses/postgresql) (7 chapitres, dont un projet final) | La base de Mémo : rôles, pg_dump testé, restauration à un instant (PITR), réplication, requêtes lentes, montée de 17 à 18 |
| 11 | [CI/CD avec GitHub Actions](courses/cicd-github-actions) (7 chapitres, dont un projet final) | Mémo testé, construit et publié sur GHCR |
| 12 | [CI/CD avec GitLab](courses/gitlab-ci) (7 chapitres, dont un projet final) | Mémo sur ta propre instance GitLab : runner, pipelines, merge requests, registre, environnements |
| 13 | [Jenkins - l'intégration continue en entreprise](courses/jenkins) (6 chapitres, dont un projet final) | Le Jenkins de l'équipe en code : plugins figés, JCasC, agent SSH, Jenkinsfile, secrets masqués, reconstruction sans un clic |
| 14 | [Cryptographie appliquée](courses/cyber-cryptographie) (8 chapitres, dont un projet final) | Akwaba et le laboratoire Lagune : HMAC, AES-GCM, Argon2id, X25519 et Ed25519, autorité et TLS, erreurs classiques exploitées puis réparées, ML-KEM, puis un échange de dossiers chiffré, signé et protégé du rejeu |
| 15 | [Identités et accès](courses/cyber-identites) (8 chapitres, dont un projet final) | Les accès d'Akwaba : revue des comptes, TOTP et son relais, clés d'accès, Keycloak avec OpenID Connect et PKCE, droits qui refusent par défaut, certificats SSH courts, sudo, Zero Trust avec nginx, puis un outil d'arrivées, de départs et de droits temporaires |
| 16 | [DevSecOps](courses/devsecops) (9 chapitres, dont un projet final) | Vigie, une API volontairement vulnérable à sécuriser |
| 17 | [Vault - gérer les secrets](courses/vault) (7 chapitres, dont un projet final) | Les secrets de Mémo : KV, politiques, AppRole, Vault Agent, PostgreSQL dynamique, Transit, audit |
| 18 | [Terraform](courses/terraform-iac) (7 chapitres, dont un projet final) | L'infrastructure de Mémo en code, provider Docker |
| 19 | [Ansible](courses/ansible) (8 chapitres, dont un projet final) | Mémo sur deux serveurs systemd : nginx, rôles, Vault, déploiement progressif |
| 20 | [Observabilité](courses/observabilite) (9 chapitres, dont un projet final) | Mémo observable : Prometheus, Grafana, Loki, alertes, SLO, traces OpenTelemetry et Tempo |
| 21 | [SRE et gestion des incidents](courses/sre) (7 chapitres, dont un projet final) | Mémo sous astreinte : routage Alertmanager, inhibition, runbooks, incident, post-mortem, chaos |
| 22 | [MLOps - du notebook à la production](courses/mlops) (8 chapitres, dont un projet final) | Le modèle de risque de Kori Microfinance : entraînement reproductible, MLflow et registre, API FastAPI, tests et barrière de promotion, dérive (PSI), données versionnées (DVC) et validées (pandera), orchestration (Prefect), réentraînement et retour arrière |
| 23 | [Kubernetes - préparation CKA](courses/kubernetes-cka) (12 chapitres, dont un projet final) | Mémo sur un cluster kind, Gateway API ; ordonnancement, etcd, dépannage du cluster |
| 24 | [GitOps - Helm et Argo CD](courses/gitops) (6 chapitres, dont un projet final) | Mémo en GitOps : chart Helm, Argo CD, promotion et retour arrière |
| 25 | [Sécurité de Kubernetes](courses/securite-k8s) (6 chapitres, dont un projet final) | Mémo durci : Pod Security, comptes de service, Kyverno, Trivy, kube-bench |
| 26 | [ML sur Kubernetes](courses/ml-kubernetes) (6 chapitres, dont un projet final) | Le modèle de Kori sur un cluster kind : entraînement en Job et CronJob, API et init container, HPA sous charge, canari Argo Rollouts jugé sur le taux de refus, GPU et KServe, livraison par Argo CD |

Chaque cours est rejoué de bout en bout par le banc d'essai sur une machine GitHub Actions neuve.

## Mises en situation

Après les cours, la page `/missions` propose des projets comme en entreprise : une demande (qui, pourquoi, avec quelles contraintes et quels livrables), des jalons qui expliquent la démarche sans donner les commandes, des imprévus en cours de route, et un débrief qui s'ouvre une fois le jalon validé. Une mise en situation est un cours avec `kind: mission` et un bloc `mission:` ; elle est vérifiée et rejouée par le banc comme les autres.

| Mise en situation | Ce qu'on te confie |
|---|---|
| [Notéo : migrer Mémo vers Kubernetes, en GitOps](courses/mission-noteo) (6 jalons, ~6 h) | Reprendre un Mémo en Compose, le migrer sur kind avec un chart Helm et Argo CD sans perdre une note, passer une mise à jour urgente sans erreur, puis documenter et rendre compte |
| [Lumio : une semaine d'astreinte sur Mémo](courses/mission-lumio) (5 jalons, ~4 h) | Superviser Mémo avec des alertes testées, gérer l'incident d'une mise en production qui « perd » les notes sans en perdre une, corriger avec un garde-fou, puis écrire le post-mortem sans reproche |
| [Ardoise : le serveur a brûlé](courses/mission-ardoise) (5 jalons, ~4 h) | Après l'incendie du datacenter : inventaire d'un bucket jamais testé (dump tronqué, WAL manquant), reprise PostgreSQL par sauvegarde de base et WAL, RPO mesuré, restauration chronométrée, post-mortem et vérificateur de sauvegardes |
| [Sika : un projet MLOps de A à Z](courses/mission-sika) (6 jalons, ~7 h) | Partir de zéro sur la fraude au paiement mobile : cadrage chiffré, modèle traçable dans MLflow, seuil choisi sur le coût des erreurs, API et Prometheus, tests et barrière par canal, campagne d'hameçonnage détectée par le rappel et réentraînement, runbook, fiche modèle et compte rendu |

## Veille

La page `/veille` rassemble chaque matin (6 h, heure de Paris) les actualités DevOps et DevSecOps tirées de flux RSS officiels, classées par thème en français. Détails : [docs/veille.md](docs/veille.md).

## Blog

La page `/blog` réunit des erreurs vécues et des conseils du terrain : le message exact, la cause, la solution en quelques commandes, et le chapitre qui explique la notion. Un article est un fichier Markdown dans `courses/blog/`, validé comme les cours. Écrire un article : [docs/blog.md](docs/blog.md).

## Comptes et CLI

- **Connexion** : GitHub OAuth (voir [docs/connexion-github.md](docs/connexion-github.md)). En local, `AUTH_DEV_LOGIN=true` ajoute une connexion sans GitHub.
- **Progression** : étapes faites, meilleur score de quiz, 3 tentatives de quiz par chapitre sur 24 h. Sans compte, la progression reste dans le navigateur, puis elle est importée à la connexion.
- **CLI `pipeline`** ([cli/pipeline.py](cli/pipeline.py)) : l'élève l'installe sur sa VM depuis sa page profil, puis `pipeline check docker-dca 13` exécute les vérifications. Le serveur juge les résultats (les valeurs attendues ne quittent jamais la plateforme) et enregistre les étapes validées.
- **Tableau de bord et certificats** : le profil montre les chapitres terminés, la série de jours d'affilée, un calendrier d'activité et le prochain chapitre conseillé. Un cours entièrement validé (étapes vérifiées par `pipeline check`, 70 % à chaque quiz) donne un certificat à l'adresse publique vérifiable, à ajouter sur LinkedIn.
- **Backoffice** (`/admin`) : rôles élève, éditeur et admin. Les admins gèrent utilisateurs, rôles, certificats, actualités et avis, avec un journal d'audit ; éditeurs et admins modifient le contenu des cours, validé en direct puis envoyé en pull request (GitOps). Voir [docs/backoffice.md](docs/backoffice.md).
- **Mode focus** : sur un chapitre, masque l'en-tête et le sommaire pour pratiquer sans distraction (Échap pour sortir).
- **Examen blanc et révision** : examen chronométré sur tout le cours (55 questions en 90 min), score par module ; la page Révision reprend les questions ratées en répétition espacée (rappels à 1, 3, 7 et 21 jours, jusqu'à les maîtriser).
- **Référencement et partage** : `sitemap.xml` et `robots.txt` générés depuis le catalogue, image de partage par cours (LinkedIn, Slack…), données structurées schema.org `Course` ; l'adresse vient de `PUBLIC_URL`.
- **Lab** ([lab/](lab/)) : une VM Multipass prête pour le chapitre 01, en une commande. Sans rien installer : les cours marqués `codespaces: true` (Git, Kubernetes, Terraform, DevSecOps, CI/CD, Observabilité) ont un bouton « Ouvrir dans Codespaces », un terminal dans le navigateur avec Docker et la CLI ([.devcontainer/lab](.devcontainer/lab/BIENVENUE.md)). Linux et Docker restent sur la VM : ils ont besoin de systemd.

## Qualité et observabilité

- **Banc d'essai des cours** ([bench/](bench/)) : rejoue le parcours d'un élève sur une machine neuve, à chaque modification d'un cours et chaque lundi.
- **Tests** : pytest (API), Playwright (parcours complets sur la stack Docker), ESLint ; Dependabot pour les dépendances.
- **Observabilité** ([docs/observabilite.md](docs/observabilite.md)) : métriques Prometheus, tableau de bord Grafana « as code », logs JSON avec identifiant de requête. En local : `docker compose --profile observabilite up -d`.

## Production

Un serveur Linux, Traefik (HTTPS Let's Encrypt) et Docker Compose, déployé par GitHub Actions à chaque push sur `main` : tests → build → scan Trivy → images sur ghcr.io → déploiement SSH. Guide pas à pas : [docs/deploiement.md](docs/deploiement.md).

## Structure

```
pipeline/
├── courses/      contenu des cours (Markdown + YAML) → docs/format-cours.md
├── cli/          CLI `pipeline check` (Python, sans dépendance)
├── backend/      API FastAPI : chargement des cours, quiz, scores
├── frontend/     site Next.js
├── deploy/       production : Compose + Traefik, préparation du serveur
├── bench/        banc d'essai des cours (rejoue le parcours d'un élève)
├── lab/          VM Multipass prête pour le cours (cloud-init)
├── observability/ Prometheus et Grafana (tableau de bord généré par script)
├── docs/         documentation du projet
├── .github/      CI GitHub Actions
└── docker-compose.yml
```

## Feuille de route

| Phase | Contenu | Statut |
|---|---|---|
| 0 | Monorepo, Compose, format des cours, chapitre 13 converti | ✅ |
| 1 | Module Images complet, comptes GitHub, progression et scores | ✅ |
| 1 bis | Migrations Alembic, CI/CD et fichiers de production | ✅ |
| 1 ter | Serveur et domaine : **mise en ligne**, autres modules Docker | ⏳ |
| 2 | CLI `pipeline check` : validation des étapes sur la machine de l'élève | ✅ |
| 3 | Infra de la plateforme : Ansible, K3s, Helm, ArgoCD, Loki | |
| 4 | Terminal dans le navigateur avec environnements isolés et éphémères | |
| 5 | Nouveaux cours : Linux, DevSecOps, CI/CD, Terraform, Kubernetes | ✅ |
| 5 bis | Partie « Veille » : actualités DevOps et DevSecOps chaque matin | ✅ |
| 6 | Cours Git (8 chapitres) | ✅ |
| 7 | Cours Ansible (7 chapitres) | ✅ |
| 8 | Cours Observabilité (6 chapitres) | ✅ |
| 9 | Cours GitOps (5 chapitres) | ✅ |
| 10 | Cours suivant : sécurité de Kubernetes | |
