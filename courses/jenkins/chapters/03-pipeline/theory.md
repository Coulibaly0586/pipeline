## Le pipeline vit avec le code

Le **Jenkinsfile** décrit le pipeline, et il est **dans le dépôt** de l'application : il se relit, se versionne, et évolue avec le code qu'il construit. Le job Jenkins, lui, dit seulement « va chercher le Jenkinsfile dans ce dépôt ».

```groovy
pipeline {
  agent { label 'python' }
  options {
    timestamps()
    timeout(time: 10, unit: 'MINUTES')
  }
  stages {
    stage('Tests') {
      steps {
        sh 'python3 -m pytest -q --junitxml=rapport.xml tests/'
      }
      post {
        always { junit 'rapport.xml' }
      }
    }
  }
}
```

| Élément | Rôle |
|---|---|
| `agent { label 'python' }` | où tourne le pipeline |
| `options` | horodatage des journaux, et un délai maximum : un build bloqué ne bloque pas l'agent pour toujours |
| `stages` / `stage` / `steps` | les étapes, visibles dans l'interface |
| `post { always { junit … } }` | publier le rapport de tests, **même si les tests échouent** |

C'est la syntaxe **déclarative** : structurée, validée avant l'exécution. L'ancienne syntaxe *scriptée* (du Groovy libre) se rencontre encore, mais on ne l'écrit plus pour un nouveau pipeline.

## Le job, en code aussi

Le plugin **Job DSL** décrit les jobs en code, et JCasC l'exécute au démarrage :

```yaml
jobs:
  - script: |
      pipelineJob('memo') {
        definition {
          cpsScm {
            scm { git { remote { url('git://git/memo.git') }; branch('*/main') } }
            scriptPath('Jenkinsfile')
          }
        }
      }
```

## Lancer un build par l'API

Un `POST` vers Jenkins exige un jeton anti-CSRF, le **crumb**, obtenu dans la même session (cookie) :

```bash
crumb=$(curl -s -c cookies -u "admin:$MDP" "$J/crumbIssuer/api/json" | python3 -c "import json, sys; print(json.load(sys.stdin)['crumb'])")
curl -s -b cookies -u "admin:$MDP" -H "Jenkins-Crumb: $crumb" -X POST "$J/job/memo/build"
```

Puis on lit le résultat : `GET $J/job/memo/<numéro>/api/json?tree=result,building`. Le script `outils/lancer.sh` de l'étape fait tout ça, et attend la fin du build.
