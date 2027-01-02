Une solution possible : celle du banc d'essai, appliquée et vérifiée automatiquement à chaque modification du cours. La tienne peut être différente et tout aussi juste : ce sont les vérifications qui comptent.

## Les choix importants

- On signe tout (expéditeur, destinataire, numéro, contenu), puis on chiffre : la signature elle-même reste invisible.
- À la réception : ouvrir, vérifier la signature, puis les champs, et n'écrire le fichier qu'à la fin.
- Le destinataire signé empêche de détourner un colis, le numéro croissant empêche de le rejouer.
- `envelopper.py`, du chapitre 4, est réutilisé tel quel : pas de seconde version du chiffrement à maintenir.
- La procédure des clés prévoit un recouvrement de sept jours, puis la destruction de l'ancienne clé.

## Les fichiers

`echange.py` :

```python
"""Échange de dossiers entre la Clinique Akwaba et le laboratoire Lagune.

    ./labo python echange.py envoyer  CLAIR COLIS NUMERO     (chez Akwaba)
    ./labo python echange.py recevoir COLIS CLAIR            (chez Lagune)

Le colis est signé par Akwaba, puis chiffré pour Lagune. Le numéro d'envoi empêche de rejouer un ancien colis.
"""
import json
import sys
from pathlib import Path

from cryptography.exceptions import InvalidSignature, InvalidTag
from cryptography.hazmat.primitives import serialization

from envelopper import fermer, ouvrir

CLES, JOURNAL = Path("cles"), Path("echange/recus.txt")
DOMAINE = b"akwaba-lagune/colis/v1\0"      # une signature faite ici ne vaut nulle part ailleurs


def publique(nom):
    return serialization.load_pem_public_key((CLES / f"{nom}.pub").read_bytes())


def privee(nom):
    return serialization.load_pem_private_key((CLES / f"{nom}.key").read_bytes(), None)


def envoyer(clair: bytes, numero: int) -> bytes:
    entete = json.dumps({"de": "akwaba", "pour": "lagune", "numero": numero}).encode()
    message = len(entete).to_bytes(4, "big") + entete + clair
    signature = privee("akwaba-signature").sign(DOMAINE + message)      # 64 octets
    return fermer(signature + message, publique("lagune"))


def recevoir(colis: bytes, dernier: int) -> tuple[bytes, int]:
    contenu = ouvrir(colis, privee("lagune"))
    signature, message = contenu[:64], contenu[64:]
    publique("akwaba-signature").verify(signature, DOMAINE + message)      # avant de lire quoi que ce soit
    taille = int.from_bytes(message[:4], "big")
    entete, clair = json.loads(message[4:4 + taille]), message[4 + taille:]
    if (entete["de"], entete["pour"]) != ("akwaba", "lagune"):
        raise ValueError("colis destiné à quelqu'un d'autre")
    if entete["numero"] <= dernier:
        raise ValueError("colis déjà reçu, ou plus ancien que le dernier")
    return clair, entete["numero"]


if __name__ == "__main__":
    action, source, cible = sys.argv[1], Path(sys.argv[2]), Path(sys.argv[3])
    try:
        if action == "envoyer":
            cible.write_bytes(envoyer(source.read_bytes(), int(sys.argv[4])))
        else:
            dernier = int(JOURNAL.read_text().split()[-1]) if JOURNAL.exists() else 0
            clair, numero = recevoir(source.read_bytes(), dernier)
            cible.write_bytes(clair)
            JOURNAL.parent.mkdir(exist_ok=True)
            with JOURNAL.open("a") as journal:
                print(numero, file=journal)
    except (InvalidTag, InvalidSignature):
        sys.exit("REFUSÉ : colis modifié, ou qui ne vient pas d'Akwaba")
    except ValueError as erreur:
        sys.exit(f"REFUSÉ : {erreur}")
```

`echange/conception.md` :

```markdown
# L'échange de dossiers entre Akwaba et Lagune

## Ce que l'on protège

Les dossiers envoyés chaque soir au laboratoire : personne d'autre que Lagune ne doit les lire, et Lagune doit être sûre qu'ils viennent d'Akwaba, sans modification, et qu'ils sont nouveaux.

## Contre qui

Un opérateur ou un pirate qui contrôle la plateforme d'échange : il peut lire, modifier, supprimer, recopier et remettre les colis. Aussi contre Lagune elle-même, qui voudrait présenter un colis signé à un autre laboratoire.

## Comment

Contenu signé : un en-tête JSON (`de`, `pour`, `numero`) précédé de sa longueur, puis le dossier.

- À l'envoi : signer l'ensemble avec la clé Ed25519 d'Akwaba, puis enfermer la signature et le message dans une enveloppe X25519, HKDF et AES-256-GCM, pour la clé publique de Lagune.
- À la réception : ouvrir, vérifier la signature, puis l'expéditeur, le destinataire et le numéro, et seulement alors écrire le fichier. Au moindre doute, rien n'est écrit.

## Ce qui n'est pas couvert

- La suppression d'un colis : elle se voit, car il manque un numéro, mais il faut redemander l'envoi.
- Une machine compromise chez l'un des deux partenaires.
- Le vol de la clé privée de Lagune : tous les colis gardés par l'attaquant s'ouvriraient. Elle est donc renouvelée chaque trimestre.
- L'ordinateur quantique : un dossier médical doit rester secret trente ans, l'échange X25519 devra devenir hybride avec ML-KEM.
```

`echange/procedure.md` :

```markdown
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
```

`echange/cles.csv` :

```
fichier,type,responsable,rotation_jours
sceau.key,secrete,Akwaba informatique,365
coffre.key,secrete,Akwaba informatique,365
jetons.key,secrete,Akwaba informatique,90
lagune.key,privee,Lagune informatique,90
lagune.pub,publique,Lagune informatique,90
lagune-pq.key,privee,Lagune informatique,90
lagune-pq.pub,publique,Lagune informatique,90
medecin.key,privee,le médecin signataire,730
medecin.pub,publique,le médecin signataire,730
akwaba-signature.key,privee,Akwaba informatique,365
akwaba-signature.pub,publique,Akwaba informatique,365
```
