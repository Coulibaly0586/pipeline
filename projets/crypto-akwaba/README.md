# Akwaba et Lagune : l'atelier de cryptographie

Le projet de départ du cours **Cryptographie appliquée**. La Clinique Akwaba et le laboratoire Lagune sont fictifs : patients, comptes et mots de passe sont inventés (graine fixe).

| Fichier | Rôle |
|---|---|
| `Dockerfile`, `requirements.txt`, `labo` | l'atelier : OpenSSL 3.5, `cryptography` et `argon2-cffi`, lancés par `./labo`, sans réseau |
| `donnees/` | la liste des patients, douze ordonnances, le planning des gardes, une perfusion, et l'inventaire des usages |
| `fuite/` | quinze comptes en MD5 sans sel, et une petite liste de mots |
| `intercepte/` | deux messages chiffrés avec le même nonce |
| `casse/jetons.py` | un code **volontairement dangereux**, à réparer |
| `compose.yaml`, `tls/nginx.conf` | le site de la clinique en HTTPS, sur 127.0.0.1:8445 |
| `outils/vitesse.py` | compare la vitesse de MD5 et d'Argon2id |
| `generer_donnees.py` | a produit les données : tu n'as pas à le lancer |

Les clés que tu crées vont dans `cles/`, `pki/` et `tls/serveur/`. Elles ne servent qu'au labo : ne les réutilise nulle part.
