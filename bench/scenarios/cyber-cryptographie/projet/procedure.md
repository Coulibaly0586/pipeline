# Les clés de l'échange Akwaba-Lagune

## Créer

Chaque partenaire crée sa paire sur sa propre machine, avec `openssl genpkey`. La clé privée n'en sort jamais. On échange les clés publiques, puis on compare leur empreinte par téléphone, à un numéro déjà connu :

```bash
openssl pkey -pubin -in cles/lagune.pub -outform DER | sha256sum
```

## Ranger

La clé privée est lisible par le seul compte qui fait tourner l'échange (`chmod 600`), dans un coffre dès que possible, avec une copie de secours chiffrée hors du site. Jamais dans Git, jamais dans un courriel. Le fichier `cles.csv` dit qui est responsable de quoi.

## Renouveler

1. Lagune crée une nouvelle paire, et transmet la clé publique, avec la même vérification.
2. Akwaba chiffre désormais avec la nouvelle clé.
3. Pendant sept jours, Lagune essaie la nouvelle clé puis l'ancienne : les colis en route ne sont pas perdus.
4. Lagune détruit l'ancienne clé privée, et ses copies. Tant qu'elle existe, les anciens colis peuvent être ouverts.

## Une clé est volée

1. Arrêter les envois, et prévenir l'autre partenaire par téléphone.
2. Créer une nouvelle paire, et rejeter l'ancienne clé publique des deux côtés.
3. Clé de signature d'Akwaba volée : tout colis reçu depuis la date probable du vol est douteux, et se vérifie avec la clinique.
4. Clé de chiffrement de Lagune volée : considérer tous les anciens colis comme lus. Prévenir la direction et la personne chargée des données personnelles, car une notification peut être obligatoire.
5. Chercher comment le vol a eu lieu avant de reprendre : sinon, la nouvelle clé suivra.
