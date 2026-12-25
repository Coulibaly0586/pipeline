## La méthode

Toujours dans le même ordre, du général au particulier :

| Commande | Ce qu'elle dit |
|---|---|
| `kubectl get pods -o wide` | l'état (`Running`, `Pending`, `CrashLoopBackOff`…), les redémarrages, le nœud |
| `kubectl describe pod <nom>` | la configuration réelle **et les événements** : la cause est presque toujours là |
| `kubectl logs <pod>` (`--previous`) | ce que l'application a écrit (avant le dernier plantage avec `--previous`) |
| `kubectl get events --sort-by=.lastTimestamp` | la chronologie du namespace |
| `kubectl exec -it <pod> -- sh` | entrer dans le conteneur pour tester de l'intérieur |

## Les pannes classiques

| Symptôme | Cause habituelle |
|---|---|
| `ImagePullBackOff`, `ErrImagePull` | étiquette d'image fausse, registre privé sans identifiants |
| `CrashLoopBackOff` | l'application démarre puis s'arrête : lire `logs --previous` |
| `Running` mais `0/1 READY` | la readinessProbe échoue : mauvais port, mauvais chemin, application lente |
| `Pending` | aucun nœud ne convient : ressources demandées trop grandes, PVC non lié, nodeSelector |
| `OOMKilled` | limite de mémoire dépassée |

> 💡 À l'examen CKA, le dépannage représente une part importante des points : `describe` et les événements sont tes meilleurs alliés.
