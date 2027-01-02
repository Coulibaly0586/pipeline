"""Change une valeur dans un fichier chiffré en AES-CTR, sans connaître la clé."""
from pathlib import Path

chiffre = bytearray(Path("symetrique/perfusion.ctr").read_bytes())
position = "patient=P0118;dose=0850;unite=mg".index("0850")      # le format du message est connu
ancien, nouveau = b"0850", b"8500"
for i in range(4):
    chiffre[position + i] ^= ancien[i] ^ nouveau[i]
Path("symetrique/perfusion-falsifiee.ctr").write_bytes(chiffre)
