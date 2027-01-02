## Trois familles de preuves

- ce que l'on **sait** : mot de passe, code secret ;
- ce que l'on **possède** : téléphone, clé matérielle, carte ;
- ce que l'on **est** : empreinte digitale, visage.

La double authentification (**MFA**) demande des preuves de **deux familles différentes**. Un mot de passe et une question secrète, c'est deux fois la même famille : celui qui vole l'un peut voler l'autre.

Le mot de passe seul ne suffit plus. Il se réutilise d'un site à l'autre, se devine et se tape sur de faux sites. Quand un site se fait voler sa base, des robots essaient aussitôt les mêmes couples partout ailleurs : c'est le **bourrage d'identifiants**.

## Comment marche un code à six chiffres

À l'inscription, le QR code donne un **secret** à ton téléphone. Ensuite, le serveur et le téléphone font le même calcul, chacun de son côté (**TOTP**, RFC 6238) :

1. compter les tranches de 30 secondes depuis 1970 ;
2. calculer un HMAC de ce nombre avec le secret ;
3. en extraire six chiffres.

Aucun réseau n'est nécessaire : le téléphone peut être en mode avion. Et le serveur doit garder le secret **lisible** pour refaire le calcul : s'il est volé, tous les codes futurs le sont. Il se chiffre donc au repos.

## Vérifier un code, sérieusement

- **Tolérer une tranche** avant et après : les horloges ne sont pas parfaites.
- **Refuser un code déjà utilisé**, même encore valable : quelqu'un a pu le lire par-dessus l'épaule.
- **Limiter les essais** : six chiffres, c'est un million de possibilités. Sans limite, un robot finit par tomber juste.

## Ce qu'un code n'empêche pas

Un faux site peut **relayer** en direct : tu lui donnes ton mot de passe et ton code, il les tape aussitôt sur le vrai site, et garde la session. Le code était bon, et toujours valable. Des outils tout prêts font cela automatiquement.

| Méthode | Mieux qu'un mot de passe seul ? | Résiste au relais ? | Son point faible |
|---|---|---|---|
| SMS | oui | non | numéro détourné chez l'opérateur (**SIM swap**) |
| Application (TOTP) | oui | non | le code se tape n'importe où |
| Notification à accepter | oui | non | la **fatigue** : on envoie 50 demandes la nuit, jusqu'au « oui » |
| Notification avec un nombre à recopier | oui | non | règle la fatigue, pas le relais |
| **Clé d'accès, clé matérielle** | oui | **oui** | la procédure de secours |

En 2022, la fatigue des notifications a ouvert les portes d'Uber à un attaquant : il a fini par écrire à l'employé en se faisant passer pour le support.

Le guide du NIST (**SP 800-63B-4**, 2025) demande aux services de niveau intermédiaire (AAL2) de **proposer** une méthode résistante à l'hameçonnage. Il classe le SMS et l'appel vocal parmi les méthodes à usage restreint.

> Une MFA imparfaite vaut toujours bien mieux que pas de MFA. On active ce qui existe aujourd'hui, et on prévoit mieux pour les comptes sensibles.
