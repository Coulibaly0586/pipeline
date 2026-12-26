# Le backoffice

Le backoffice (`/admin`) permet de gérer la plateforme sans toucher au serveur : contenu des cours, utilisateurs et rôles, certificats, actualités, avis des élèves, avec un journal de toutes les actions.

## Rôles

| Rôle | Accès |
|---|---|
| **Élève** | aucun : pour lui, `/admin` n'existe pas (404) |
| **Éditeur** | contenu des cours et glossaire, propositions de modification |
| **Admin** | tout : vue d'ensemble, utilisateurs et rôles, certificats, actualités, avis, journal d'audit, contenu |

- Les rôles sont stockés en base et se changent depuis **Utilisateurs et rôles**.
- Les comptes déclarés dans la configuration du serveur sont **toujours admin** : on ne peut ni les rétrograder, ni les suspendre, ni les supprimer depuis le backoffice. C'est la garantie de ne jamais perdre l'accès. Le premier admin se déclare donc ainsi, de préférence par son identifiant GitHub :
  - `ADMIN_GITHUB_IDS` (recommandé) : identifiants numériques GitHub, séparés par des virgules. Ils ne changent jamais, alors qu'un pseudo libéré par un renommage peut être repris par quelqu'un d'autre, qui deviendrait admin. Trouver le sien : `gh api users/<login> --jq .id`, ou `https://api.github.com/users/<login>`. Une valeur non numérique empêche l'API de démarrer.
  - `ADMIN_LOGINS` : pseudos. À chaque connexion d'un admin déclaré ainsi, l'API écrit dans ses logs l'identifiant à mettre dans `ADMIN_GITHUB_IDS`. Les comptes de développement (`AUTH_DEV_LOGIN`) n'y comptent que tant que la connexion de développement est active : en production, une ancienne session de développement n'a aucun droit.
- Un admin ne peut pas modifier son propre rôle ni se suspendre.
- Côté API, toutes les routes vérifient le rôle à chaque appel et répondent **404** à un compte sans droit (on ne révèle pas qu'une zone d'administration existe).

## Ce que fait un admin

| Page | Actions |
|---|---|
| Vue d'ensemble | chiffres clés, dernières actions |
| Utilisateurs et rôles | recherche, filtre par rôle, fiche : changer le rôle, **suspendre** (sessions coupées, connexion refusée), remettre la progression à zéro, supprimer le compte (confirmation par le login) |
| Certificats | liste, **révocation** (l'adresse publique ne confirme plus le certificat) |
| Actualités | état de chaque source, collecte immédiate, masquer un article (il ne revient pas à la collecte suivante) |
| Avis des élèves | les chapitres les moins utiles en tête, avec les commentaires |
| Journal d'audit | qui a fait quoi, sur quoi, quand ; rien ne s'y efface |

## Analyse pédagogique

Ouverte aux éditeurs et aux admins (`/admin/analyse`), par cours et par période (7, 30, 90 jours ou depuis le début) :

- **parcours chapitre par chapitre** : élèves qui ont commencé, puis terminé chaque chapitre (toutes les étapes et le quiz), avec l'avis « ce chapitre t'a aidé ? ». Une chute brutale signale un abandon ;
- **étapes qui bloquent** : seulement les vraies difficultés (au moins un élève bloqué, 2 essais ou plus en moyenne, ou un passage sur deux en échec), avec les vérifications qui échouent le plus et un lien direct vers le fichier dans l'éditeur ;
- **questions les plus ratées** : taux d'erreur aux quiz, examens et révisions ; une question avec moins de 3 réponses passe après les tendances solides.

Chaque `pipeline check` est enregistré (table `check_attempts`) : le verdict et les numéros des vérifications ratées, **jamais la sortie des commandes**, qui peut contenir des informations de la machine de l'élève. Supprimer un compte efface aussi ces données.

## Le contenu, en GitOps

Le backoffice ne modifie **jamais** les fichiers du serveur : ils seraient écrasés au déploiement suivant, sans relecture ni historique. Une modification suit le même chemin que du code :

```
éditeur du backoffice ──► validation en direct (le chargeur des cours, mêmes règles que la CI)
        │
        ▼
panier de modifications ──► pull request GitHub (branche backoffice/…, un seul commit)
                                   │
                                   ▼
                     CI + banc d'essai ──► fusion par un humain ──► déploiement
```

- **Éditer** : arborescence des cours, n'importe quel fichier `.md` ou `.yaml` (chapitre, théorie, étapes et leurs vérifications, quiz, `course.yaml`, glossaire).
- **Créer** : un chapitre complet (ajouté à `course.yaml`), une nouvelle étape.
- **Valider** : chaque modification est rechargée par le vrai chargeur des cours ; une erreur (champ manquant, chapitre introuvable, renvoi de glossaire cassé…) s'affiche tout de suite et bloque l'envoi.
- **Proposer** : le panier (gardé dans le navigateur) devient une pull request. La page **Propositions** suit son état (en relecture, fusionnée, fermée).

### Configurer l'envoi des pull requests

1. Sur GitHub : *Settings → Developer settings → Fine-grained tokens → Generate new token*.
2. **Repository access** : seulement ce dépôt.
3. **Permissions** : *Contents* en lecture et écriture, *Pull requests* en lecture et écriture. Rien d'autre.
4. Une durée d'expiration (90 jours par exemple), à renouveler.
5. Dans `.env` (et les secrets du serveur) : `GITHUB_CONTENT_TOKEN=…`.

Sans jeton, l'éditeur fonctionne (lecture, création, validation) mais le bouton d'envoi reste désactivé.

> 💡 Pour qu'aucune proposition ne soit fusionnée sans contrôle, protège la branche `main` (*Settings → Branches*) : pull request obligatoire, CI verte requise.

## API

| Route | Rôle |
|---|---|
| `GET /api/admin/overview` | admin |
| `GET /api/admin/users`, `GET/PATCH/DELETE /api/admin/users/{id}`, `DELETE /api/admin/users/{id}/progress` | admin |
| `GET /api/admin/certificates`, `DELETE /api/admin/certificates/{id}` | admin |
| `GET /api/admin/news/sources`, `GET /api/admin/news/items`, `PATCH /api/admin/news/items/{id}`, `POST /api/admin/news/fetch` | admin |
| `GET /api/admin/feedback`, `GET /api/admin/audit` | admin |
| `GET /api/admin/content/status`, `tree`, `file`, `proposals` ; `POST validate`, `scaffold/chapter`, `proposals` | éditeur ou admin |

Tests : `backend/tests/test_backoffice.py` (rôles, garde-fous, suspension, suppression, actualités, chemins refusés, validation, pull request simulée) et `frontend/e2e/backoffice.spec.ts`.
