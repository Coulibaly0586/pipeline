## La demande

L'équipe produit lance **stats**, un second service (une autre instance de Mémo, version `stats-1.0`). Il doit être publié à l'adresse **`https://stats.memo.lab`**, avec le même niveau d'exigence que Mémo.

| Exigence | Détail |
|---|---|
| le service | `stats` dans `compose.yaml`, construit depuis `./app`, `MEMO_VERSION=stats-1.0`, dans le seul réseau `back`, à l'adresse `10.10.2.20` |
| le nom | `stats.memo.lab`, un **alias** du proxy dans la zone `memo.lab` |
| le certificat | signé par l'AC du lab, pour le **seul** nom `stats.memo.lab`, valable 90 jours au plus, clé en `600` |
| HTTPS | servi par le proxy avec **son** certificat (pas celui de Mémo), TLS 1.2 et 1.3, HTTP renvoie vers HTTPS, HSTS |
| l'isolation | seul le proxy joint `stats` sur le port 8080 ; le healthcheck continue de passer |

`www.memo.lab` doit continuer de servir Mémo, et seulement Mémo.

## Méthode

Tout a été vu dans les chapitres 2, 4, 5 et 6. Avance couche par couche, et vérifie chaque couche avant de passer à la suivante : le nom (`dig`), le certificat (`openssl verify`), HTTPS (`curl --cacert`, `openssl s_client -servername`), le pare-feu (`nc -zv` depuis `intrus`).
