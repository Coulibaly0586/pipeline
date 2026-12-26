## Grafana

Prometheus stocke et interroge ; **Grafana** affiche. Il se branche sur des **sources de données** (Prometheus, Loki, bases SQL…) et compose des **tableaux de bord** faits de **panneaux** : courbes, valeurs uniques, jauges, tableaux.

## Tout en code : le provisioning

Un tableau de bord construit à la souris vit dans la base de Grafana : il disparaît avec le conteneur, et personne ne sait qui l'a modifié. Le **provisioning** charge au démarrage, depuis des fichiers versionnés :

```
grafana/
├── provisioning/
│   ├── datasources/sources.yml        ← les sources de données
│   └── dashboards/fournisseur.yml     ← où trouver les tableaux de bord
└── dashboards/
    └── memo.json                      ← le tableau de bord, en JSON
```

- Chaque source a un **uid** fixe (`prometheus`), que les panneaux référencent : rien ne casse quand on recrée Grafana.
- Pour modifier un tableau de bord : l'éditer dans Grafana, **exporter** son JSON (Share › Export), le remplacer dans le dépôt, commiter. C'est exactement ainsi qu'est versionné celui de la plateforme Pipeline (`observability/grafana/`).

## Un bon tableau de bord

Les **quatre signaux dorés** (le livre *Site Reliability Engineering* de Google) suffisent à savoir si un service va bien :

| Signal | Pour Mémo |
|---|---|
| **Trafic** | requêtes par seconde, par route |
| **Erreurs** | part des réponses 5xx |
| **Latence** | p95 de la durée des requêtes |
| **Saturation** | ressources proches de leur limite (CPU, mémoire, disque) |

En haut l'essentiel, en un coup d'œil ; plus bas le détail. Une unité sur chaque panneau (req/s, %, secondes).

> ⚠️ Grafana ouvre un compte `admin` / `admin` si on ne fixe pas de mot de passe. Le mot de passe va dans un fichier `.env`, jamais dans `compose.yaml` ni dans le dépôt.
