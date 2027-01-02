"""A produit les fichiers du labo (graine fixe) : tu n'as pas à le lancer. Tout est inventé.

    docker run --rm -v "$PWD:/travail" crypto-akwaba python generer_donnees.py
"""
import hashlib
import random
from pathlib import Path

from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes

ICI, R = Path(__file__).parent, random.Random(2027)


def ecrire(chemin, contenu):
    f = ICI / chemin
    f.parent.mkdir(parents=True, exist_ok=True)
    f.write_bytes(contenu if isinstance(contenu, bytes) else contenu.encode())


prenoms = "Awa Koffi Mariam Yao Fatou Ange Issouf Adjoua Serge Aminata Jean Rokia Didier Salimata Marc Nadia".split()
motifs = ["diabète", "hypertension", "grossesse", "paludisme", "asthme", "contrôle annuel", "fracture"]
ecrire("donnees/patients.csv", "id,prenom,motif\n" + "".join(f"P{i:04d},{R.choice(prenoms)},{R.choice(motifs)}\n" for i in range(1, 301)))
medicaments = [("Amoxicilline", "500 mg"), ("Paracétamol", "1 g"), ("Metformine", "850 mg"), ("Amlodipine", "5 mg")]
for i in range(1, 13):
    nom, dose = R.choice(medicaments)
    ecrire(f"donnees/ordonnances/ord-{i:03d}.txt", f"Clinique Akwaba - ordonnance {i:03d}\nPatient : P{R.randrange(1, 301):04d}\nMédicament : {nom}\nDose : {dose}\n")
# chaque ligne fait 32 octets, soit deux blocs AES : les répétitions sautent aux yeux en mode ECB
ecrire("donnees/gardes.txt", "".join(f"{R.choice(['CHIRURGIE ', 'URGENCES  ', 'PEDIATRIE ']):<16}{R.choice(['EQUIPE JOUR', 'EQUIPE NUIT']):<15}\n" for _ in range(200)))
ecrire("donnees/perfusion.txt", "patient=P0118;dose=0850;unite=mg\n")

# --- la fuite : des mots de passe en MD5, sans sel
mots = sorted(set("""abidjan accueil admin akwaba amour ananas ange attieke azerty baobab basilique bassam bienvenue bouake bonjour cacao cafe
chaton cheval chocolat cocody coeur daloa dauphin dimanche docteur doudou elephant espoir famille fanta felicite fleur foot football gagnoa garba
hopital infirmiere iphone jardin jetaime jesus juin kedjenou korhogo lagune lion lundi lune maman mangue marseille medecin merci motdepasse mouton
musique nature ocean orange papa paradis paris password patient plage plateau poisson prince princesse printemps pharmacie secret senoufo soleil
sante samedi savane tigre treichville vacances vanille vendredi victoire yamoussoukro yopougon 123456 12345678 qwerty""".split()))
R.shuffle(mots)
ecrire("fuite/mots.txt", "\n".join(mots) + "\n")
faibles = ["soleil", "akwaba2024", "motdepasse", "soleil", "yopougon2025", "123456", "chocolat", "elephant2026", "azerty", "doudou2024", "garba", "princesse2025"]
forts = ["T4mbour-lagune-verre-9", "pirogue bleue sous la pluie", "x8#Lk!29vQz_pW"]
comptes = [f"agent{i:02d}" for i in range(1, 16)]
secrets_ = faibles + forts
R.shuffle(secrets_)
ecrire("fuite/comptes.csv", "compte,md5\n" + "".join(f"{c},{hashlib.md5(s.encode()).hexdigest()}\n" for c, s in zip(comptes, secrets_)))

# --- deux messages chiffrés avec la même clé ET le même nonce (chapitre 6)
cle, nonce = R.randbytes(32), R.randbytes(16)
connu = "AVIS A TOUT LE PERSONNEL : la reunion de service est deplacee a jeudi 14 heures, salle Comoe, au premier etage.\n"
cache = "CONFIDENTIEL direction : la clinique rachete le laboratoire Lagune, annonce officielle prevue le 3 mai 2027.\n"
for nom, texte in (("message1", connu), ("message2", cache)):
    c = Cipher(algorithms.AES(cle), modes.CTR(nonce)).encryptor()
    ecrire(f"intercepte/{nom}.enc", c.update(texte.encode()) + c.finalize())
ecrire("intercepte/message1.txt", connu)
