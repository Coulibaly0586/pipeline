# La partie « Veille »

La page `/veille` rassemble (l'ancienne adresse `/informations` y redirige) les actualités DevOps et DevSecOps : nouvelles versions des outils, annonces des projets, avis de sécurité. Elles sont collectées **chaque matin à 6 h (heure de Paris)**.

## Comment ça marche

```
service news (python -m app.news schedule --at 06:00)
   │  chaque matin
   ▼
flux RSS / Atom officiels ──► lecture sécurisée (defusedxml) ──► classement par thème
                                                                     │
                                       PostgreSQL : news_items ◄─────┘ (dédoublonnage par URL)
                                                │
                         GET /api/news?tag=&source=&page= ──► page /veille
```

- **Sources** : uniquement des flux **publics et officiels**, prévus pour être lus par des programmes. Aucune page n'est « scrapée ».
- **Résumés en français** : si `ANTHROPIC_API_KEY` est configurée, chaque nouvel article reçoit, à la collecte, un résumé en français de deux ou trois phrases écrit par Claude à partir du texte publié dans son flux (voir plus bas). Sinon, la page affiche l'extrait d'origine.
- **Langue** : titres et extraits d'origine (souvent en anglais), avec des **thèmes en français** : Kubernetes, Conteneurs, CI/CD, Infrastructure as code, Sécurité, Observabilité, Cloud, Linux, Serveurs et bases, IA et DevOps.
- **Politesse** : chaque flux est demandé au plus une fois par jour, avec les en-têtes `If-None-Match` / `If-Modified-Since` (un flux inchangé répond 304, sans contenu).
- **Conservation** : les 30 articles les plus récents par flux, gardés 90 jours.
- **Versions** : les flux `releases.atom` de GitHub, en ne gardant que les versions stables (pas de bêta ni de release candidate).
- **Sources généralistes** (Red Hat, The New Stack, LeMagIT, CERT-FR) : un article n'est gardé que s'il touche une technologie DevOps précise, pas seulement « la sécurité » ou « l'IA ».

## Les sources

| Thème | Sources |
|---|---|
| Projets et éditeurs | Kubernetes, GitHub Changelog, GitLab, HashiCorp, OpenTofu, AWS DevOps, Prometheus, Grafana, Red Hat |
| Sécurité | GitHub Security, Snyk, GitGuardian, CERT-FR (ANSSI) |
| Médias | The New Stack, DevOps.com, LeMagIT |
| Versions (GitHub) | Kubernetes, Docker Engine, Terraform, OpenTofu, Ansible, Helm, Argo CD, Trivy, Prometheus |

Certains sites (CNCF, Docker, OpenSSF, CISA) refusent les clients automatisés : ils ne sont **pas** contournés. Leurs annonces importantes arrivent par les flux de versions GitHub ou par les médias.

Ajouter une source : une ligne `Source(...)` ou `_release(...)` dans [backend/app/news.py](../backend/app/news.py), puis `python -m app.news fetch` pour l'essayer.

## Résumés en français

[backend/app/resumes.py](../backend/app/resumes.py) appelle l'API Claude pour chaque **nouvel** article, une seule fois (le résumé est enregistré dans `news_items.resume_fr`) :

- **Entrée** : le titre et le texte publié dans le flux (jusqu'à 6 000 caractères) ; aucune page n'est récupérée en plus.
- **Sortie** : deux ou trois phrases en français, 450 caractères environ, sans rien inventer ; la page les marque « Résumé automatique » et garde le lien vers la source, qui fait foi.
- **Coût borné** : effort `low`, au plus `NEWS_SUMMARY_MAX` résumés par collecte (80 par défaut), modèle réglable par `NEWS_SUMMARY_MODEL` (`claude-opus-5-5` par défaut ; `claude-haiku-5-5` coûte bien moins pour ce travail simple).
- **Sans risque pour la collecte** : une erreur de l'API, une limite de débit ou un refus laissent l'article sans résumé ; la collecte continue.

## Commandes

```bash
# Collecter tout de suite (dans le conteneur ou le venv du backend)
docker compose exec news python -m app.news fetch

# Le service planifié (lancé par docker-compose.yml)
python -m app.news schedule --at 06:00 --tz Europe/Paris
```

En production, le service `news` sort vers Internet par son propre réseau `egress`, sans aucun port publié, avec une limite de 256 Mo de mémoire.

## Tests

`backend/tests/test_news.py` : lecture RSS et Atom, refus d'une « bombe XML », classement, nettoyage du HTML, calcul du prochain passage, dédoublonnage, filtrage des sources généralistes, cache HTTP (304) et API. `frontend/e2e/veille.spec.ts` : la page et ses filtres.
