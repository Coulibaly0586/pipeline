## Paralléliser

Les tests et la vérification de la syntaxe ne dépendent pas l'un de l'autre : ils peuvent tourner **en même temps**, sur les deux exécuteurs de l'agent.

```groovy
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
```

## Garder ce que le build produit

Un build qui produit quelque chose (une archive, un paquet, un rapport) l'**archive** : on le retrouve sur la page du build, même quand l'agent a été nettoyé.

```groovy
stage('Paquet') {
  steps {
    sh 'tar -czf memo.tar.gz memo.py'
    archiveArtifacts artifacts: 'memo.tar.gz', fingerprint: true
  }
}
```

Mais un Jenkins qui garde **tous** les builds et tous leurs artefacts finit par remplir son disque : on limite l'historique.

```groovy
options {
  buildDiscarder(logRotator(numToKeepStr: '20'))
}
```

## Quand ça casse

Un test qui échoue fait échouer son étape, et le pipeline s'arrête : le build est **rouge** (`FAILURE`), et les étapes suivantes (le paquet, la publication) ne tournent pas. C'est le rôle de la CI : rien de cassé ne part plus loin. Un bloc `post` donne un message clair, à l'endroit où l'équipe regarde :

```groovy
post {
  failure { echo 'ÉCHEC : le build de Mémo est rouge, voir les tests ci-dessus.' }
  success { echo 'Mémo est vert.' }
}
```

En entreprise, `failure` envoie un message à l'équipe (courriel, messagerie), pas seulement une ligne dans la console.
