## Le vrai test du « tout en code »

Tout ce cours repose sur une promesse : **Jenkins se reconstruit depuis le code**. Une promesse qu'on n'a jamais vérifiée n'en est pas une. Le projet final la vérifie de la façon la plus brutale : supprimer le volume de Jenkins (`jenkins_home`, tout son état), puis le redémarrer.

Si quelque chose a été configuré à la main pendant le cours (un identifiant, un réglage, un job), il **disparaît**. Tout ce qui est en code revient.

| Ce qui revient | D'où |
|---|---|
| Jenkins, sa version, ses plugins | l'image (`Dockerfile`, `plugins.txt`) |
| la sécurité, l'administrateur | `casc.yaml` et `.env` |
| l'agent, sa clé | `casc.yaml`, la clé montée, l'image de l'agent |
| les identifiants | `casc.yaml` et `.env` |
| les jobs | Job DSL dans `casc.yaml` |
| le pipeline | le `Jenkinsfile`, dans le dépôt |

Ce qui ne revient **pas**, et c'est voulu : l'historique des builds. Il n'est pas de la configuration.

## Le build de nuit

Un second job, `memo-nuit`, construit la branche principale chaque nuit, même sans commit : il détecte ce qui casse sans que le code change (une dépendance, un outil de l'agent). Son déclencheur est en code :

```groovy
pipelineJob('memo-nuit') {
  properties { pipelineTriggers { triggers { cron { spec('H 2 * * *') } } } }
  definition { /* le même cpsScm que le job memo */ }
}
```

`H` (*hash*) : Jenkins choisit une minute fixe mais différente pour chaque job, pour que tous les builds de nuit ne démarrent pas à 2 h 00 pile.

## La reconstruction, documentée

Le jour où le serveur de Jenkins meurt, la personne d'astreinte doit pouvoir le reconstruire **sans toi** : quelques commandes, dans un fichier du dépôt.
