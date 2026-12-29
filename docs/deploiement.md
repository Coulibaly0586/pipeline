# Mettre Pipeline en ligne

Un serveur Linux, Docker Compose, Traefik pour le HTTPS, et une CI/CD GitHub Actions qui déploie à chaque push sur `main`.

```
 git push main ──► CI : tests ─► build ─► scan Trivy ─► push ghcr.io ─► SSH : pull + up -d
                                                                          │
 Internet ──► Traefik :443 (Let's Encrypt) ──► frontend ──► backend ──► PostgreSQL
              réseau proxy                      réseau app    réseau data (interne)
```

Le serveur ne compile rien : il télécharge les images construites et scannées par la CI. Seul Traefik est joignable depuis Internet.

## 1. Le serveur

- Ubuntu **24.04**, 2 vCPU, 4 Go de RAM (ex. Hetzner CX22, ~4-5 €/mois).
- À la création, ajoute **ta** clé SSH publique.

Sur ton PC, crée une **clé dédiée au déploiement** (elle ira dans les secrets GitHub, nulle part ailleurs) :

```bash
ssh-keygen -t ed25519 -f ~/.ssh/pipeline_deploy -C "ci-deploy" -N ""
```

Prépare le serveur (Docker, utilisateur `deploy`, pare-feu, SSH par clé uniquement) :

```bash
scp deploy/setup-server.sh root@IP_DU_SERVEUR:
ssh root@IP_DU_SERVEUR "bash setup-server.sh \"$(cat ~/.ssh/pipeline_deploy.pub)\""
```

## 2. Le domaine

Chez ton registrar, crée un enregistrement DNS :

| Type | Nom | Valeur |
|---|---|---|
| A | `pipeline` (ou `@`) | IP du serveur |

Vérifie la propagation : `dig +short pipeline.ton-domaine.fr` doit afficher l'IP.

## 3. La connexion GitHub de production

Crée une **nouvelle** OAuth App (voir [connexion-github.md](connexion-github.md)) avec :

- Homepage URL : `https://pipeline.ton-domaine.fr`
- Callback URL : `https://pipeline.ton-domaine.fr/auth/github/callback`

## 4. Le fichier `.env` du serveur

```bash
scp deploy/.env.prod.example deploy@IP_DU_SERVEUR:/opt/pipeline/.env
ssh deploy@IP_DU_SERVEUR
chmod 600 /opt/pipeline/.env
nano /opt/pipeline/.env        # DOMAIN, ACME_EMAIL, POSTGRES_PASSWORD, GITHUB_*
```

Mot de passe de base solide : `openssl rand -base64 32`.

## 5. Les images publiques sur ghcr.io

Après le premier passage de la CI sur `main`, va sur **github.com/Coulibaly0586?tab=packages**. Pour `pipeline-backend` et `pipeline-frontend` : *Package settings* → *Change visibility* → **Public**. Le serveur pourra alors les télécharger sans identifiants.

## 6. Les secrets du dépôt

Sur GitHub : *Settings* → *Environments* → **New environment** `production`, puis ajoute :

| Secret | Valeur |
|---|---|
| `DEPLOY_HOST` | IP (ou nom) du serveur |
| `DEPLOY_SSH_KEY` | contenu de `~/.ssh/pipeline_deploy` (la clé **privée**) |
| `DEPLOY_KNOWN_HOSTS` | sortie de `ssh-keyscan -t ed25519 IP_DU_SERVEUR` (vérifie l'empreinte !) |

Et une **variable** d'environnement `DOMAIN` = `pipeline.ton-domaine.fr` (utilisée pour vérifier le site après déploiement).

> Astuce : dans l'environnement `production`, active *Required reviewers* pour valider chaque déploiement à la main.

## 7. Premier déploiement

Pousse sur `main` (ou relance le dernier workflow) : la CI teste, construit, scanne, publie, puis déploie. Le premier certificat HTTPS est obtenu automatiquement en quelques secondes.

## Variante : derrière le Caddy d'une autre application

Sur un serveur où une autre application tient déjà les ports 80 et 443 avec Caddy (c'est le cas de `pipeline.techledger.io`), Pipeline ne lance **pas** son Traefik : il rejoint le réseau commun `proxy`, et ce Caddy lui transmet les requêtes.

1. Sur le serveur, dans `~/pipeline` : `docker-compose.prod.yml`, `compose.proxy.yaml`, `backup/` et le `.env`, avec en tête :

   ```
   COMPOSE_FILE=docker-compose.prod.yml:compose.proxy.yaml
   ```

   `compose.proxy.yaml` désactive Traefik et donne au frontend le nom `pipeline` sur le réseau `proxy` (qui doit exister : `docker network create proxy`).

2. `docker compose pull && docker compose up -d` : base, migrations, backend, veille, frontend, sauvegardes.

3. Dans la configuration du Caddy existant, un bloc pour le domaine :

   ```
   pipeline.techledger.io {
   	encode zstd gzip
   	header {
   		Strict-Transport-Security "max-age=31536000; includeSubDomains"
   		X-Content-Type-Options "nosniff"
   		X-Frame-Options "DENY"
   		Referrer-Policy "strict-origin-when-cross-origin"
   		Permissions-Policy "camera=(), microphone=(), geolocation=(), payment=()"
   		-Server
   	}
   	reverse_proxy pipeline:3000
   }
   ```

   Sur `pipeline.techledger.io`, ce bloc est dans `~/space/docker-compose.override.yml` (la configuration `partage` du Caddy de `space`, qui sert déjà le portfolio). Avant de recréer Caddy, on valide la configuration dans un conteneur jetable, puis on recrée **de force** (Compose ne voit pas qu'une configuration écrite dans le fichier a changé) :

   ```bash
   cd ~/space
   docker compose run --rm --no-deps -T web caddy validate --config /etc/caddy/partage.caddy --adapter caddyfile
   docker compose up -d --no-deps --force-recreate web        # quelques secondes de coupure pour tous les sites
   ```

   Retour arrière : remettre `docker-compose.override.yml.avant-pipeline`, puis la même commande.

La limitation de débit de Traefik n'existe pas dans le Caddy standard : sur ce serveur, elle n'est pas appliquée.

## Exploitation

```bash
ssh deploy@IP_DU_SERVEUR
cd /opt/pipeline
docker compose -f docker-compose.prod.yml ps          # état des services
docker compose -f docker-compose.prod.yml logs -f backend
```

**Revenir à une version précédente** : chaque image est taguée `sha-<commit>`.

```bash
sed -i 's/^TAG=.*/TAG=sha-1234567/' .env
docker compose -f docker-compose.prod.yml up -d
```

(Une migration de base déjà appliquée ne se défait pas toute seule : `docker compose -f docker-compose.prod.yml run --rm migrate alembic downgrade -1` si nécessaire, **après** une sauvegarde, voir plus bas.)

## Sauvegardes

Le service `backup` (toujours actif) sauvegarde la base **chaque nuit à 3 h UTC** dans `/opt/pipeline/backups` :

- `quotidiennes/` : les 7 dernières ; `hebdomadaires/` : celle du dimanche, sur 4 semaines (`BACKUP_KEEP_DAILY`, `BACKUP_KEEP_WEEKLY`) ;
- format `pg_dump --format=custom` (compressé), **vérifié** avec `pg_restore --list` avant de remplacer quoi que ce soit : une sauvegarde ratée ne laisse aucun fichier et n'efface pas les précédentes ;
- au premier démarrage, ou après un arrêt de plus d'un jour, une sauvegarde part tout de suite ;
- le conteneur est *unhealthy* si la dernière réussite date de plus de 26 h, et une alerte part (profil `observabilite`).

```bash
ls -lh /opt/pipeline/backups/quotidiennes
docker compose -f docker-compose.prod.yml exec backup sh /backup.sh once   # une sauvegarde tout de suite
docker compose -f docker-compose.prod.yml logs backup
```

**Restaurer** (remplace toutes les données actuelles) :

```bash
cd /opt/pipeline
docker compose -f docker-compose.prod.yml stop backend news           # plus d'écriture pendant la restauration
docker compose -f docker-compose.prod.yml exec backup sh /backup.sh once   # filet : l'état actuel, au cas où
docker compose -f docker-compose.prod.yml exec backup   sh /backup.sh restore /backups/quotidiennes/pipeline-AAAA-MM-JJ_HHMM.dump
docker compose -f docker-compose.prod.yml start backend news
```

La CI rejoue ce scénario à chaque push (`deploy/backup/test.sh`) : vraie base, sauvegarde, données effacées, restauration, rotation, healthcheck, base injoignable.

**Copie hors du serveur** : une panne de disque ou un serveur compromis emporte aussi `/opt/pipeline/backups`. Le profil `sauvegarde-distante` copie les sauvegardes toutes les heures vers un stockage compatible S3 (Backblaze B2, Scaleway, OVH, Cloudflare R2, AWS) :

```bash
COMPOSE_PROFILES=observabilite,sauvegarde-distante
BACKUP_S3_PROVIDER=Other
BACKUP_S3_ENDPOINT=s3.eu-central-003.backblazeb2.com
BACKUP_S3_ACCESS_KEY_ID=...
BACKUP_S3_SECRET_ACCESS_KEY=...
BACKUP_REMOTE_PATH=mon-bucket/pipeline
```

- `rclone copy`, jamais `sync` : effacer les sauvegardes du serveur n'efface pas les copies distantes ; celles de plus de 60 jours sont supprimées (`BACKUP_REMOTE_KEEP_DAYS`).
- Le conteneur ne monte les sauvegardes qu'en lecture seule.
- Donne à la clé d'accès les seuls droits sur ce bucket.

## Protections HTTP

**Content-Security-Policy** : posée par le site lui-même (`frontend/proxy.ts`), car elle contient un *nonce* qui change à chaque page. Seuls les scripts portant ce nonce s'exécutent ; un script injecté par une faille XSS est refusé par le navigateur. Le test E2E `securite.spec.ts` parcourt les pages principales et échoue à la moindre violation : une nouvelle ressource externe (image, script) doit être ajoutée à la politique dans `proxy.ts`.

**Limitation de débit** (Traefik, par adresse IP, réponse `429 Too Many Requests` au-delà) :

| Chemin | Limite | Pourquoi |
|---|---|---|
| `/_next/static/` | aucune | fichiers immuables, une trentaine par page |
| `/auth/` | 30 par minute | chaque connexion appelle l'API GitHub |
| `/api/cli/` | 120 par minute (rafale de 60) | une requête par étape vérifiée par `pipeline check` |
| tout le reste | 50 par seconde (rafale de 200) | pages et actions du site |

Les limites sont généreuses : une classe entière peut sortir par **une seule adresse IP** (NAT d'un lycée, d'une entreprise). Si des élèves reçoivent des 429, les relever dans les labels `ratelimit` de `docker-compose.prod.yml` (les 429 apparaissent dans les logs d'accès de Traefik). Derrière un CDN ou un autre proxy, il faudrait aussi régler `sourceCriterion.ipStrategy.depth`, sinon tous les visiteurs partagent l'adresse du proxy.

## Et ensuite (phase 3)

Ce déploiement « un serveur + Compose » est volontairement simple. La suite de la feuille de route le remplacera brique par brique, et chaque brique deviendra un cours : **Terraform** pour créer le serveur, **Ansible** à la place de `setup-server.sh`, **K3s + Helm + ArgoCD** à la place de Compose, **Prometheus / Grafana / Loki** pour la supervision.
