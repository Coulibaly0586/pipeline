---
title: Parallèle, artefact et historique limité
points: 45
checks:
  - name: "Le Jenkinsfile parallélise les contrôles"
    run: |-
      grep -c 'parallel {' memo/Jenkinsfile
    expect:
      gt: 0
  - name: "Le dernier build vert a archivé memo.tar.gz"
    run: |-
      set -a; . ./.env; set +a; curl -s -u "admin:$JENKINS_ADMIN_PASSWORD" "http://127.0.0.1:8099/job/memo/lastSuccessfulBuild/api/json?tree=artifacts%5BfileName%5D" | python3 -c "import json, sys; print(' '.join(a['fileName'] for a in json.load(sys.stdin)['artifacts']))"
    expect:
      contains: "memo.tar.gz"
  - name: "Les étapes Tests et Syntaxe ont tourné en parallèle"
    run: |-
      set -a; . ./.env; set +a; curl -s -u "admin:$JENKINS_ADMIN_PASSWORD" http://127.0.0.1:8099/job/memo/lastSuccessfulBuild/consoleText | grep -cE '\[Pipeline\] parallel|Branch: (Tests|Syntaxe)'
    expect:
      gt: 1
  - name: "L'historique est limité à 20 builds"
    run: |-
      set -a; . ./.env; set +a; curl -s -u "admin:$JENKINS_ADMIN_PASSWORD" http://127.0.0.1:8099/job/memo/config.xml | grep -c '<numToKeep>20</numToKeep>'
    expect:
      equals: "1"
hints:
  - "Le réglage buildDiscarder s'enregistre dans la configuration du job au premier build qui l'utilise."
  - "archiveArtifacts cherche le fichier dans l'espace de travail du build, sur l'agent."
---

Fais évoluer le `Jenkinsfile` de Mémo :

- une étape `Contrôles` qui lance **en parallèle** `Tests` (avec le rapport JUnit) et `Syntaxe` (`python3 -m py_compile memo.py`) ;
- une étape `Paquet` qui produit `memo.tar.gz` et l'**archive** ;
- l'étape `Publier` du chapitre précédent, en dernier ;
- l'historique limité aux **20** derniers builds.

```bash
cd ~/memo-jenkins
git -C memo commit -qam "Contrôles en parallèle, paquet archivé" && git -C memo push git://127.0.0.1:9418/memo.git main
./outils/lancer.sh memo
```

Dans l'interface, la vue des étapes montre `Tests` et `Syntaxe` côte à côte, et l'artefact est téléchargeable sur la page du build.
