## Où mettre le jeton de publication

Un pipeline a souvent besoin d'un secret : le jeton d'un registre d'images, le mot de passe d'un serveur de déploiement. Jamais dans le Jenkinsfile (il est dans Git), jamais dans une variable d'environnement globale de Jenkins (tous les jobs la verraient) : dans les **identifiants** (*credentials*) de Jenkins.

## Un identifiant, en code

```yaml
credentials:
  system:
    domainCredentials:
      - credentials:
          - string:
              scope: GLOBAL
              id: memo-jeton
              description: "Jeton de publication de Mémo"
              secret: "${MEMO_JETON}"
```

Le secret vient de la variable d'environnement `MEMO_JETON` du conteneur, elle-même lue dans `.env`.

## Le prêter le temps d'une étape

```groovy
stage('Publier') {
  steps {
    withCredentials([string(credentialsId: 'memo-jeton', variable: 'JETON')]) {
      sh 'echo "publication avec le jeton $JETON"'
    }
  }
}
```

La variable `JETON` n'existe **que** dans le bloc `withCredentials`. Et Jenkins **masque** sa valeur dans les journaux : la console affiche `****`.

> ⚠️ Le masquage est un filet, pas une protection : il ne reconnaît que la valeur exacte. Un secret encodé (en base64, coupé en morceaux, écrit dans un fichier archivé) passe en clair. On n'affiche jamais un secret, même « pour voir ».

Notez les guillemets **simples** autour de la commande `sh '…'` : c'est le shell de l'agent qui remplace `$JETON`. Avec des guillemets doubles, Groovy remplacerait la variable **avant**, et la valeur apparaîtrait dans la description de l'étape (Jenkins affiche d'ailleurs un avertissement « Groovy String interpolation »).
