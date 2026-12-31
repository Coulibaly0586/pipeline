## La démarche

Tout ce qui fait le Jenkins de l'équipe est dans le dépôt : l'image, les plugins figés, `casc.yaml` (sécurité, agent, identifiants, jobs), et le `Jenkinsfile` dans le dépôt de Mémo. Les secrets sont dans `.env` et dans la clé de l'agent, hors de Git. La reconstruction le prouve.

## Les jobs, en code

```yaml
jobs:
  - script: |
      def depot = { pipeline ->
        pipeline.definition {
          cpsScm {
            scm { git { remote { url('git://git/memo.git') }; branch('*/main') } }
            scriptPath('Jenkinsfile')
          }
        }
      }
      depot(pipelineJob('memo'))
      depot(pipelineJob('memo-nuit') {
        properties { pipelineTriggers { triggers { cron { spec('H 2 * * *') } } } }
      })
```

## Le Jenkinsfile final

```groovy
pipeline {
  agent { label 'python' }
  options {
    timestamps()
    timeout(time: 10, unit: 'MINUTES')
    buildDiscarder(logRotator(numToKeepStr: '20'))
  }
  stages {
    stage('Contrôles') {
      parallel {
        stage('Tests') {
          steps { sh 'python3 -m pytest -q --junitxml=rapport.xml tests/' }
          post { always { junit 'rapport.xml' } }
        }
        stage('Syntaxe') {
          steps { sh 'python3 -m py_compile memo.py' }
        }
      }
    }
    stage('Paquet') {
      steps {
        sh 'tar -czf memo.tar.gz memo.py'
        archiveArtifacts artifacts: 'memo.tar.gz', fingerprint: true
      }
    }
    stage('Publier') {
      steps {
        withCredentials([string(credentialsId: 'memo-jeton', variable: 'JETON')]) {
          sh 'echo "publication avec le jeton $JETON"'
        }
      }
    }
  }
  post {
    failure { echo 'ÉCHEC : le build de Mémo est rouge, voir les tests ci-dessus.' }
    success { echo 'Mémo est vert.' }
  }
}
```

## Les erreurs fréquentes

- **Un identifiant ou un réglage fait dans l'interface** pendant le cours : il disparaît à la reconstruction. Tout passe par `casc.yaml`.
- **`docker compose down -v`** : il supprime aussi le volume du dépôt Git, donc le code. On ne détruit que `jenkins_home`.
- **Des plugins sans version** dans `plugins.txt` : la reconstruction installe les dernières versions, et le Jenkins reconstruit n'est plus celui d'avant.
- **Des builds sur le contrôleur** « parce que c'est plus simple » : c'est donner aux pipelines l'accès à tous les secrets de Jenkins.
- **Redémarrer Jenkins pour ajouter `memo-nuit`** : le job est écrit sur le disque, mais Jenkins a déjà dressé sa liste de jobs ; il n'apparaît qu'au redémarrage suivant. On recharge `casc.yaml` à chaud (`outils/recharger.sh`).
