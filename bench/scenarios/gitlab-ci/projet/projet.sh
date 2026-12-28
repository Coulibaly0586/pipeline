# Étape 1 : le projet root/stats, le code de Mémo observable, et un pipeline qui vérifie
cd ~/memo-gitlab
T=$(grep '^GITLAB_TOKEN=' .env | cut -d= -f2-)
curl -s -X POST http://127.0.0.1:8929/api/v4/projects -H "PRIVATE-TOKEN: $T" --data "name=stats&visibility=private" > /dev/null

# (le code vient de projets/obs-memo du dépôt du cours, copié dans ~/memo-gitlab/stats)
cd stats
git init -q -b main
git remote add origin http://localhost:8929/root/stats.git
git config credential.helper '!f() { echo username=root; echo "password=$(grep ^GITLAB_TOKEN= ~/memo-gitlab/.env | cut -d= -f2-)"; }; f'
git add . && git commit -q -m "stats : Mémo observable et son pipeline"
git push -q -u origin main
