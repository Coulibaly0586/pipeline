---
title: Scanner l'image de Mémo
points: 35
checks:
  - name: "Le rapport Trivy de l'image memo:2.0.0 est enregistré (JSON)"
    run: |-
      python3 -c "import json; r=json.load(open('rapport-trivy.json')); print(r['ArtifactName'], len(r.get('Results', [])) > 0)"
    expect:
      equals: "memo:2.0.0 True"
  - name: "Le résumé des failles graves de memo:2.0.0 est noté dans trivy-resume.txt"
    run: |-
      grep -c "memo:2.0.0" trivy-resume.txt
    expect:
      gt: 0
hints:
  - "Trivy lit l'image locale par le socket Docker : monte /var/run/docker.sock dans son conteneur."
  - "La première exécution télécharge la base de vulnérabilités (quelques centaines de Mo) : le cache la garde ensuite."
---

Trivy, en conteneur et en version fixe (comme dans le cours DevSecOps), avec un cache pour sa base de vulnérabilités :

```bash
cd ~/memo-secu
docker run --rm -v /var/run/docker.sock:/var/run/docker.sock -v trivy-cache:/root/.cache -v "$PWD:/rapport" \
  aquasec/trivy:0.77.0 image --format json --output /rapport/rapport-trivy.json memo:2.0.0
```

Le même scan, en résumé lisible, limité aux failles graves qui ont un correctif :

```bash
docker run --rm -v /var/run/docker.sock:/var/run/docker.sock -v trivy-cache:/root/.cache \
  aquasec/trivy:0.77.0 image --severity HIGH,CRITICAL --ignore-unfixed memo:2.0.0 | tee trivy-resume.txt
```

Lis le résumé : le tableau *Report Summary* donne le nombre de failles par cible ; s'il y en a, le détail suit (quel paquet, quelle version corrige, quelle gravité). Un `0` signifie qu'aucune faille grave n'a de correctif disponible aujourd'hui : relance le scan dans quelques semaines, le résultat changera. En CI, la même commande avec `--exit-code 1 --severity CRITICAL` bloquerait la publication d'une image vulnérable.
