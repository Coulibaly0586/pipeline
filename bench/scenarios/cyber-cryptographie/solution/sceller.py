"""Scelle un dossier : une empreinte avec clé (HMAC) par fichier.

    ./labo python sceller.py creer    DOSSIER SCELLES.txt
    ./labo python sceller.py verifier DOSSIER SCELLES.txt
"""
import hashlib
import hmac
import sys
from pathlib import Path

CLE = Path("cles/sceau.key").read_bytes()


def sceau(fichier: Path) -> str:
    message = fichier.name.encode() + b"\0" + fichier.read_bytes()
    return hmac.new(CLE, message, hashlib.sha256).hexdigest()


action, dossier, scelles = sys.argv[1], Path(sys.argv[2]), Path(sys.argv[3])
fichiers = sorted(dossier.glob("*.txt"))
if action == "creer":
    scelles.write_text("".join(f"{sceau(f)}  {f.name}\n" for f in fichiers))
    print(len(fichiers), "fichiers scellés")
else:
    attendus = {nom: s for s, nom in (ligne.split() for ligne in scelles.read_text().splitlines())}
    faux = sorted(set(attendus) ^ {f.name for f in fichiers})       # un fichier ajouté ou supprimé
    for f in fichiers:
        if f.name in attendus and not hmac.compare_digest(sceau(f), attendus[f.name]):
            faux.append(f.name)
    print("intact" if not faux else "ALTÉRÉ : " + ", ".join(sorted(faux)))
    sys.exit(1 if faux else 0)
