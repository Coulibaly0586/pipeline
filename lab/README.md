# Lab Pipeline

Une VM Ubuntu prête pour le cours Docker, en une commande, avec [Multipass](https://canonical.com/multipass) (Windows, macOS, Linux).

```bash
multipass launch 24.04 --name pipeline --cpus 4 --memory 4G --disk 50G \
  --cloud-init https://raw.githubusercontent.com/Coulibaly0586/pipeline/main/lab/cloud-init.yaml
multipass shell pipeline
```

> **Sans rien installer ?** Les cours Kubernetes, Terraform, DevSecOps et CI/CD se suivent aussi dans GitHub Codespaces (bouton « Ouvrir dans Codespaces » sur la page du cours, environ 60 h gratuites par mois). Les cours Linux et Docker ont besoin de cette VM : Codespaces n'a pas systemd.

## Ce qu'elle contient

| | |
|---|---|
| Système | Ubuntu 24.04 LTS, 4 vCPU, 4 Go de RAM, 50 Go de disque (au-dessus des minimums du chapitre 02) |
| Outils | git, curl, tree, python3 |
| CLI | `pipeline` dans `/usr/local/bin`, prête pour `pipeline login` |
| Docker | **non installé** : c'est l'exercice du chapitre 02 |

## Au quotidien

```bash
multipass stop pipeline        # libérer la RAM de ton poste
multipass start pipeline
multipass delete --purge pipeline   # tout supprimer (repartir de zéro)
```

Partager un dossier de ton poste avec la VM : `multipass mount ~/projets pipeline:/home/ubuntu/projets`.

## Vérifier la configuration

`cloud-init.yaml` est validé avec `cloud-init schema --config-file lab/cloud-init.yaml` (paquet `cloud-init` d'Ubuntu).
