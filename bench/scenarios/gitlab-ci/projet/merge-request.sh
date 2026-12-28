# Étape 3 : un changement par merge request ; le pipeline de la MR ne fait que vérifier
cd ~/memo-gitlab/stats
git switch -q -c version-2-1
sed -i 's/os.environ.get("MEMO_VERSION", "2.0.0")/os.environ.get("MEMO_VERSION", "2.1.0")/' memo.py
git commit -q -am "stats : version 2.1.0 par défaut"
git push -q -u origin version-2-1

cd ~/memo-gitlab
curl -s -X POST "http://127.0.0.1:8929/api/v4/projects/root%2Fstats/merge_requests" \
  -H "PRIVATE-TOKEN: $(grep '^GITLAB_TOKEN=' .env | cut -d= -f2-)" \
  --data "source_branch=version-2-1&target_branch=main&title=Version 2.1.0" > /dev/null
# … attendre le pipeline de la MR (verifier seulement), puis fusionner :
#   PUT /projects/root%2Fstats/merge_requests/1/merge
