## Une valeur, plusieurs environnements

Le même chart sert partout ; seules les valeurs changent. On empile des fichiers, **le dernier l'emporte** :

```bash
helm upgrade memo charts/memo -f charts/memo/values-prod.yaml           # values.yaml, puis values-prod.yaml
helm upgrade memo charts/memo -f charts/memo/values-prod.yaml --set replicaCount=3   # --set l'emporte sur tout
```

On ne met dans `values-prod.yaml` **que ce qui diffère** des valeurs par défaut : le fichier se lit d'un coup d'œil.

## Mettre à jour, et revenir en arrière

Chaque `helm upgrade` crée une nouvelle **révision** de la release. Helm garde l'historique :

```bash
helm history memo -n memo
helm rollback memo 2 -n memo       # revenir à la révision 2 (une nouvelle révision est créée)
```

Par défaut, `helm upgrade` rend la main dès que les manifestes sont envoyés, sans savoir si les pods démarrent. Avec **`--wait`** (et `--timeout`), Helm attend que tout soit prêt, et marque la révision **failed** sinon. Avec **`--rollback-on-failure`** (Helm 4 ; `--atomic` en Helm 3), il revient tout seul à la version précédente.

> ⚠️ Un `helm upgrade` lancé à la main, depuis un poste, sans trace dans Git : c'est exactement ce que GitOps supprime. Dans les chapitres suivants, c'est Argo CD qui applique le chart, à partir de Git.

## Les outils de diagnostic

| Commande | Montre |
|---|---|
| `helm get values memo -n memo` | les valeurs appliquées à la release |
| `helm get manifest memo -n memo` | les manifestes réellement envoyés |
| `kubectl -n memo rollout status deployment/memo` | l'avancement du déploiement |
| `kubectl -n memo get events --sort-by=.lastTimestamp` | pourquoi un pod ne démarre pas |
