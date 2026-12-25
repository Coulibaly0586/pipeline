# Vigie : la cible du cours DevSecOps

Une petite API Python **volontairement vulnérable** : secret dans l'historique Git, dépendances obsolètes, injections SQL et de commande, désérialisation YAML non sûre, Dockerfile et Compose mal configurés. Le cours **DevSecOps** trouve chaque faille avec un outil automatique, puis la corrige.

> ⚠️ Ne déploie jamais Vigie telle quelle. Le jeton présent dans son historique est factice.

```bash
git clone --depth 1 --filter=blob:none --sparse https://github.com/Coulibaly0586/pipeline.git /tmp/pipeline
git -C /tmp/pipeline sparse-checkout set projets/devsecops-vigie
cp -r /tmp/pipeline/projets/devsecops-vigie ~/vigie && rm -rf /tmp/pipeline
cd ~/vigie && ./init-historique.sh
```
