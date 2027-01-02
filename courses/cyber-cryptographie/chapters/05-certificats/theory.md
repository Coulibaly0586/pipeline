## À qui est cette clé ?

Au chapitre 4, tu as pris `lagune.pub` pour argent comptant. Si un espion l'avait remplacée par la sienne, tu aurais chiffré les dossiers **pour lui**. C'est l'attaque de l'**homme du milieu**, et aucun algorithme ne l'empêche : il faut savoir à qui appartient la clé.

Un **certificat** est une phrase signée : « la clé publique X appartient à `rdv.clinique-akwaba.example`, jusqu'à telle date, signé : l'autorité Y ».

## La chaîne de confiance

- une autorité **racine** (CA), que les navigateurs et systèmes connaissent d'avance ;
- des autorités **intermédiaires**, qui signent au quotidien pendant que la clé racine reste hors ligne ;
- le certificat du **serveur**.

Vérifier un certificat, c'est répondre à **toutes** ces questions :

1. la chaîne remonte-t-elle à une racine en qui j'ai confiance ?
2. le **nom** demandé figure-t-il dans le certificat (champ *Subject Alternative Name*) ?
3. la date du jour est-elle dans la période de validité ?
4. a-t-il le droit de servir à cet usage ? a-t-il été révoqué ?

Un programme qui « désactive la vérification pour que ça marche » (`curl -k`, `verify=False`) renonce à toutes à la fois. Il chiffre toujours, mais sans savoir pour qui.

## TLS

**TLS** est le S de HTTPS. Dans sa version 1.3 (2018), une connexion se déroule ainsi :

1. le client propose ses algorithmes et une clé publique éphémère ;
2. le serveur répond avec la sienne : les deux calculent le même secret ;
3. le serveur envoie son **certificat**, et **signe** l'échange pour prouver qu'il a la clé privée ;
4. tout le reste passe en AES-GCM ou ChaCha20-Poly1305.

Tu reconnais chaque chapitre du cours. Comme les clés d'échange sont jetables, voler plus tard la clé du serveur ne permet pas de relire les anciennes conversations : c'est la **confidentialité persistante** (*forward secrecy*).

SSL, TLS 1.0 et 1.1 sont abandonnés. On sert **1.3 et 1.2**, rien d'autre.

## Des certificats de plus en plus courts

Pour les certificats publics, la durée maximale diminue par étapes :

| À partir du | Durée maximale |
|---|---|
| 15 mars 2026 | 200 jours |
| 15 mars 2027 | 100 jours |
| 15 mars 2029 | 47 jours |

Un certificat volé ou erroné fait ainsi moins longtemps des dégâts, et plus personne ne peut les renouveler à la main. En public, on utilise une autorité comme **Let's Encrypt**, avec le protocole automatique **ACME**. Une autorité privée, comme celle que tu vas monter, sert aux systèmes internes.

Le cours **Réseau** montre aussi TLS, du côté de l'administrateur : configuration, capture, dépannage. Ici, on regarde ce que chaque pièce garantit.
