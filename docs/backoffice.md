# Le backoffice

Le backoffice (`/admin`) permet de gérer la plateforme sans toucher au serveur : contenu des cours, utilisateurs et rôles, certificats, actualités, avis des élèves, avec un journal de toutes les actions.

## Rôles

| Rôle | Accès |
|---|---|
| **Élève** | aucun : pour lui, `/admin` n'existe pas (404) |
| **Éditeur** | contenu des cours et glossaire, propositions de modification |
| **Admin** | tout : vue d'ensemble, utilisateurs et rôles, certificats, actualités, avis, journal d'audit, contenu |

- Les rôles sont stockés en base et se changent depuis **Utilisateurs et rôles**.
- Les logins listés dans `ADMIN_LOGINS` sont **toujours admin** : on ne peut ni les rétrograder, ni les suspendre, ni les supprimer depuis le backoffice. C'est la garantie de ne jamais perdre l'accès. Le premier admin se déclare donc par cette variable.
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
