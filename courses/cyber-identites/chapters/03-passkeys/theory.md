## Ne plus rien avoir à voler

Une **clé d'accès** (*passkey*) est une paire de clés, comme au cours de cryptographie :

- la clé **privée** reste dans le téléphone, l'ordinateur ou la clé matérielle ;
- le site ne garde que la clé **publique**. Si sa base est volée, l'attaquant n'a rien d'utilisable.

L'empreinte digitale ou le code **déverrouille** la clé, dans l'appareil. Le site ne reçoit jamais l'empreinte.

Le standard s'appelle **WebAuthn** (W3C) ; avec le protocole vers les clés matérielles, il forme **FIDO2**.

## La connexion, pas à pas

1. Le site envoie un **défi** : des octets aléatoires, à usage unique.
2. Le navigateur y ajoute **l'adresse réelle du site** : ni l'utilisateur ni la page ne peuvent la changer.
3. L'appareil demande l'empreinte ou le code, puis **signe** le tout.
4. Le site vérifie la signature, le défi, **l'adresse**, et le compteur.

Sur `clinique-akwaba-connexion.example`, le navigateur refuse : aucune clé n'existe pour ce domaine. Et s'il signait quand même, la fausse adresse serait dans la signature. L'utilisateur n'a plus besoin de repérer le piège.

## Ce que le serveur doit vérifier

| Contrôle | Sinon |
|---|---|
| le défi est le sien, et ne sert qu'une fois | une ancienne réponse est rejouée |
| l'adresse (*origin*) et le domaine (*rp id*) sont les bons | le relais redevient possible |
| la signature, avec la clé publique enregistrée | n'importe qui entre |
| l'utilisateur a été vérifié (*user verification*) | un téléphone volé déverrouillé suffit |
| le compteur n'a pas reculé | une clé clonée passe inaperçue |

Beaucoup de clés synchronisées laissent leur compteur à zéro : dans ce cas, il n'apprend rien. Les bibliothèques le savent. **On n'écrit pas ces contrôles soi-même** : on en utilise une, et on lui donne les bonnes valeurs attendues.

## Synchronisée, ou liée à un appareil ?

- **Synchronisée** : copiée par le compte Apple, Google ou un gestionnaire de mots de passe sur tous tes appareils. Pratique, et tu ne perds rien si le téléphone tombe à l'eau. Mais sa protection dépend aussi de ce compte.
- **Liée à l'appareil** : elle ne sort jamais, comme dans une clé matérielle. C'est le choix des administrateurs. Il en faut **deux** : une dans un tiroir fermé.

Pour le NIST, une clé synchronisée peut atteindre le niveau AAL2, pas le plus élevé, AAL3.

## Le maillon faible : « j'ai perdu mon téléphone »

Si un appel au support suffit pour remettre la connexion à zéro, l'attaquant appellera le support. La procédure de **secours** doit être aussi solide que la connexion : se présenter avec une pièce d'identité, faire confirmer par le responsable, codes de secours imprimés et rangés. Et **prévenir la personne** par un autre canal à chaque réinitialisation.
