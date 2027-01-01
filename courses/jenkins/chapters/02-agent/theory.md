## Le contrôleur ne construit rien

Le **contrôleur** Jenkins planifie les builds, garde l'historique, les identifiants et la configuration. Un build qui tourne **sur** le contrôleur a accès à tout ça : un `Jenkinsfile` malveillant (ou juste maladroit) peut lire les secrets de tous les projets, remplir le disque, ou faire tomber Jenkins. La règle, recommandée par Jenkins lui-même : **zéro exécuteur sur le contrôleur**, les builds tournent sur des **agents**.

```yaml
jenkins:
  numExecutors: 0
```

## Un agent SSH

L'agent le plus simple : une machine (ici un conteneur) avec Java et un serveur SSH. Le contrôleur s'y connecte avec une **clé dédiée**, y dépose son programme d'agent, et lui envoie le travail.

| Pièce | Où |
|---|---|
| la clé privée | dans les **identifiants** de Jenkins (créés par JCasC, depuis un fichier monté) |
| la clé publique | sur l'agent (`JENKINS_AGENT_SSH_PUBKEY` de l'image `jenkins/ssh-agent`) |
| l'**étiquette** | `python` : un pipeline demande `agent { label 'python' }`, Jenkins choisit un agent qui l'a |

```yaml
jenkins:
  nodes:
    - permanent:
        name: agent-python
        labelString: python
        remoteFS: /home/jenkins/agent
        numExecutors: 2
        launcher:
          ssh:
            host: agent
            port: 22
            credentialsId: agent-ssh
            sshHostKeyVerificationStrategy: nonVerifyingKeyVerificationStrategy
credentials:
  system:
    domainCredentials:
      - credentials:
          - basicSSHUserPrivateKey:
              scope: SYSTEM
              id: agent-ssh
              username: jenkins
              privateKeySource:
                directEntry:
                  privateKey: "${readFile:/run/secrets/agent_key}"
```

`${readFile:…}` : JCasC lit le contenu d'un fichier monté dans le conteneur. La clé ne va jamais dans le YAML.

> ⚠️ `nonVerifyingKeyVerificationStrategy` n'est acceptable que sur un réseau interne de laboratoire. En production, on fixe l'empreinte de la clé d'hôte de l'agent (`manuallyProvidedKeyVerificationStrategy`).

## L'outillage de l'agent

L'agent fournit les outils des builds : ici, Python et pytest. On construit une image d'agent à partir de l'image officielle, avec ce qu'il faut, et chaque équipe peut avoir ses agents (Python, Java, Node…) avec leur étiquette.
