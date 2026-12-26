## Un chart, plusieurs environnements

```
charts/memo/
├── values.yaml           ← le commun
├── values-staging.yaml   ← ce qui diffère en staging
└── values-prod.yaml      ← ce qui diffère en production
argocd/
├── memo-staging.yaml     ← Application : chart + values-staging.yaml → namespace memo-staging
└── memo-prod.yaml        ← Application : chart + values-prod.yaml    → namespace memo-prod
```

Pour beaucoup d'environnements ou de clusters, un **ApplicationSet** génère les Applications à partir d'une liste ou des dossiers du dépôt, et le modèle *app of apps* fait qu'une seule Application en crée toutes les autres.

## La promotion

**Promouvoir**, c'est faire passer une version testée en staging vers la production. En GitOps, c'est **un commit** dans les valeurs de la production :

1. un commit change la version en staging ; Argo CD la déploie ;
2. on vérifie (tests, tableaux de bord, alertes du cours Observabilité) ;
3. un commit change la version en production, idéalement par une **pull request** relue.

Chaque étape est tracée dans l'historique Git : qui a promu quoi, quand, et pourquoi.

## Le retour arrière

La production va mal après la promotion ? Pas de `kubectl` ni de `helm rollback` : **`git revert`** du commit fautif, puis `git push`. Argo CD redéploie l'état précédent. Le retour arrière lui-même est tracé, relu et réversible (cours Git, chapitre 3).

## Protéger la production

| Pratique | Effet |
|---|---|
| `main` protégée, pull request obligatoire | personne ne pousse seul en production |
| les **AppProjects** d'Argo CD | une équipe ne déploie que dans ses namespaces, depuis ses dépôts |
| synchronisation manuelle en production (au choix) | un humain valide le moment du déploiement |
| secrets hors de Git, ou chiffrés (Sealed Secrets, SOPS, External Secrets) | Git reste lisible sans exposer de secret |
