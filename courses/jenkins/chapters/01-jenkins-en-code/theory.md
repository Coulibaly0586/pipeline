## Pourquoi encore Jenkins

GitHub Actions et GitLab CI sont plus récents, mais Jenkins tourne toujours dans une grande partie des entreprises, en particulier les grandes : des milliers de pipelines existants, des besoins (réseau interne, matériel spécifique) que les CI hébergées couvrent mal. Le savoir exploiter **proprement** reste une compétence recherchée, et souvent une mission : « reprendre le Jenkins que personne n'ose toucher ».

## Le Jenkins « à la main », et ses problèmes

Le Jenkins classique s'installe avec un assistant, se configure en cliquant, et ses plugins se mettent à jour depuis l'interface. Au bout de deux ans : personne ne sait comment il est configuré, une mise à jour de plugin casse tout, et le serveur ne peut plus être reconstruit. C'est le « serveur flocon de neige » : unique, fragile, irremplaçable.

## Jenkins en code

| Quoi | Comment |
|---|---|
| la version de Jenkins | l'image `jenkins/jenkins:2.580.3-lts-jdk21`, une version **LTS** (support long) |
| les plugins | `plugins.txt`, avec leurs **versions figées**, installés dans l'image |
| la configuration | un fichier YAML, lu au démarrage par le plugin **Configuration as Code** (JCasC) |
| les secrets | des variables d'environnement, jamais dans le YAML versionné |

```dockerfile
FROM jenkins/jenkins:2.580.3-lts-jdk21
ENV JAVA_OPTS="-Djenkins.install.runSetupWizard=false" \
    CASC_JENKINS_CONFIG=/var/jenkins_home/casc.yaml
COPY plugins.txt /usr/share/jenkins/ref/plugins.txt
RUN jenkins-plugin-cli --plugin-file /usr/share/jenkins/ref/plugins.txt
```

`runSetupWizard=false` : pas d'assistant d'installation, la configuration vient du code.

## Un JCasC minimal

```yaml
jenkins:
  systemMessage: "Le Jenkins de l'équipe Mémo, entièrement en code"
  securityRealm:
    local:
      allowsSignup: false
      users:
        - id: admin
          password: "${JENKINS_ADMIN_PASSWORD}"     # remplacé au démarrage par la variable d'environnement
  authorizationStrategy:
    loggedInUsersCanDoAnything:
      allowAnonymousRead: false
```

JCasC remplace `${VARIABLE}` par la variable d'environnement du conteneur : le mot de passe reste dans `.env`, hors de Git.

## Parler à Jenkins en ligne de commande

Tout ce que montre l'interface existe en JSON, en ajoutant `/api/json` à l'adresse :

```bash
curl -s -u "admin:$JENKINS_ADMIN_PASSWORD" http://127.0.0.1:8099/api/json
curl -sI http://127.0.0.1:8099/login | grep X-Jenkins      # la version
```
