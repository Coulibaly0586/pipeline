## Ce que TLS apporte

La capture du chapitre 3 montrait la requête HTTP en clair. **TLS** chiffre la connexion, et garantit trois choses :

| Garantie | Contre |
|---|---|
| **confidentialité** | quelqu'un sur le chemin qui lit les données |
| **intégrité** | quelqu'un qui les modifie au passage |
| **identité du serveur** | quelqu'un qui se fait passer pour lui |

Les deux premières viennent du chiffrement. La troisième vient du **certificat** : un document qui dit « la clé publique X appartient à `www.memo.lab` », **signé** par une autorité de certification (**AC**, *CA*) en qui le client a confiance.

## La chaîne de confiance

```
AC racine (dans le magasin de confiance du client)
   └── signe ──► certificat de www.memo.lab (présenté par le serveur)
```

Le client vérifie :

1. que la signature remonte à une AC de **son** magasin de confiance ;
2. que le certificat est **valide aujourd'hui** (dates `notBefore` / `notAfter`) ;
3. que le nom demandé figure dans le certificat, dans l'extension **SAN** (*Subject Alternative Name*). Le champ `CN` ne compte plus pour les navigateurs.

Sur Internet, l'AC est publique (Let's Encrypt, par exemple, gratuite et automatisée avec ACME). Dans une entreprise, on a souvent sa **propre AC** pour les services internes : c'est ce que fait ce chapitre, avec `openssl`.

## Les erreurs à reconnaître

| Message (curl, openssl) | Cause |
|---|---|
| `unable to get local issuer certificate` | le client ne connaît pas l'AC (il lui manque `--cacert`, ou l'AC n'est pas installée) |
| `certificate has expired` | la date de fin est passée |
| `no alternative certificate subject name matches` | le nom demandé n'est pas dans le SAN |
| `wrong version number` | on parle TLS à un port qui répond en HTTP clair (ou l'inverse) |

## Les bons réglages

- **TLS 1.2 et 1.3** seulement : les versions plus anciennes ont des failles connues.
- **HTTP renvoie vers HTTPS** (`301`), et l'en-tête **HSTS** (`Strict-Transport-Security`) dit au navigateur de ne plus jamais essayer en HTTP.
- La **clé privée** ne se partage pas, ne se commite pas, et n'est lisible que par son propriétaire (`600`).
- Des certificats **courts** (90 jours, bientôt moins), renouvelés automatiquement : une clé qui fuit ne sert pas longtemps.

> 💡 Le **SNI** : le client donne le nom demandé dès le début de la poignée de main TLS. C'est ainsi qu'un seul serveur sert plusieurs certificats sur le même port 443.
