# Mémo : le projet du cours CI/CD

L'API de notes du cours Linux, avec ses **tests** et un **Dockerfile**. Dans le cours **CI/CD GitHub Actions**, tu la publies sur ton propre dépôt GitHub et tu construis son pipeline complet : tests, matrice, image sur GHCR, sécurité, versions et workflows réutilisables.

```bash
git clone --depth 1 --filter=blob:none --sparse https://github.com/Coulibaly0586/pipeline.git /tmp/pipeline
git -C /tmp/pipeline sparse-checkout set projets/cicd-memo
cp -r /tmp/pipeline/projets/cicd-memo ~/memo-ci && rm -rf /tmp/pipeline
cd ~/memo-ci && python3 -m unittest discover -s tests -v
```
