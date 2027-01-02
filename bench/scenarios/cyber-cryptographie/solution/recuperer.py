"""Même clé et même nonce : chiffré1 XOR chiffré2 = clair1 XOR clair2. Le clair 1 est connu."""
from pathlib import Path

c1, c2, clair1 = (Path(f"intercepte/{f}").read_bytes() for f in ("message1.enc", "message2.enc", "message1.txt"))
Path("erreurs/message2.txt").write_bytes(bytes(a ^ b ^ c for a, b, c in zip(c1, c2, clair1)))
