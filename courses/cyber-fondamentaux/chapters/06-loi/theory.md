> Ce chapitre donne des repères, pas un conseil juridique. Les textes changent : avant une vraie mission, lis la version en vigueur, ou demande à un juriste.

## La même commande, un métier ou un délit

Ce qui distingue un pentester d'un pirate n'est ni l'outil ni l'intention : c'est **l'autorisation**, écrite, donnée par quelqu'un qui en a le pouvoir, **avant** le test.

| Pays | Texte | Accès frauduleux à un système |
|---|---|---|
| **Côte d'Ivoire** | loi n° 2013-451 du 19 juin 2013 sur la cybercriminalité, modifiée en 2023 | article 4 : prison et amende |
| **France** | article 323-1 du Code pénal | jusqu'à 3 ans de prison et 100 000 € d'amende, davantage si des données sont modifiées ou si l'État est visé |

« Je voulais juste aider », « la porte était ouverte », « je n'ai rien cassé » ne protègent pas. Et la cible d'un test peut être hébergée chez quelqu'un d'autre : le client doit avoir le droit de t'autoriser.

## Ce que contient une autorisation

- **qui** autorise, et qui teste ;
- **quoi** : les adresses exactes, et ce qui est **exclu** ;
- **quand** : début, fin, heures permises ;
- **comment** : les techniques interdites (en général, le déni de service) ;
- **qui appeler** si quelque chose tombe, ou si tu découvres une vraie intrusion ;
- ce que deviennent les **données** vues pendant le test.

Le **doute vaut un non**. Une adresse voisine, un prestataire, un compte trouvé par hasard : on s'arrête, et on demande.

## Les données personnelles

Une **donnée personnelle** se rapporte à une personne identifiable : un nom, un téléphone, parfois une adresse IP. Les données de **santé** sont dites sensibles, et mieux protégées encore.

| | Côte d'Ivoire | Union européenne |
|---|---|---|
| Texte | loi n° 2013-450 du 19 juin 2013 | RGPD |
| Autorité | ARTCI | une par pays, la CNIL en France |

Le RGPD fixe une règle précise en cas de fuite :

- prévenir l'autorité dans les **72 heures** après en avoir pris connaissance, sauf si un risque pour les personnes est improbable (article 33) ;
- prévenir aussi **les personnes** quand le risque est élevé pour elles (article 34), en termes simples.

En Côte d'Ivoire, adresse-toi à l'**ARTCI** pour connaître les obligations et la procédure en vigueur. Le réflexe est le même partout : établir les faits, prévenir tôt, et ne rien cacher.

## Divulguer de façon responsable

Tu tombes sur une faille dans le site de quelqu'un, sans l'avoir cherchée ? N'explore pas davantage, ne télécharge rien. Préviens l'organisation (souvent par un fichier `/.well-known/security.txt`), donne-lui le temps de corriger, et passe par un **CERT** si elle ne répond pas. Certaines entreprises ont un programme de *bug bounty* : ses règles sont l'autorisation, lis-les avant.

## Un peu d'éthique

La loi fixe un minimum. En sécurité, tu verras des courriels privés, des salaires, des dossiers médicaux. Trois questions aident :

- ai-je **besoin** de regarder cela pour faire mon travail ?
- serais-je à l'aise si la personne concernée me voyait faire ?
- si je me trompe, qui en subit les conséquences ?
