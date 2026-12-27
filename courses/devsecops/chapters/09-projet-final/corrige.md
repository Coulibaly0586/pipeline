Une solution possible : celle du banc d'essai, appliquée et vérifiée automatiquement à chaque modification du cours. La tienne peut être différente et tout aussi juste : ce sont les vérifications qui comptent.

## Les choix importants

- Trois règles Semgrep, une par catégorie : désérialisation, hachage de mot de passe, aléa pour un secret.
- Corrections : `json.loads`, `hashlib.pbkdf2_hmac` avec un sel, `secrets.token_hex`.
- `securite.sh` enchaîne les barrières et échoue si une seule échoue.

## Les fichiers

`semgrep/regles.yml` :

```yaml
# Règles de l'audit de Relais (solution de référence du banc)
rules:
  - id: pickle-donnees-recues
    languages: [python]
    severity: ERROR
    message: "pickle.loads exécute du code caché dans les données : utilise json.loads."
    pattern: pickle.loads(...)
  - id: md5-mot-de-passe
    languages: [python]
    severity: ERROR
    message: "MD5 ne protège pas un mot de passe : utilise hashlib.pbkdf2_hmac ou scrypt, avec un sel."
    pattern: hashlib.md5(...)
  - id: random-pour-un-secret
    languages: [python]
    severity: ERROR
    message: "random est prévisible : un jeton se tire avec le module secrets."
    pattern-either:
      - pattern: random.choice(...)
      - pattern: random.random(...)
      - pattern: random.randint(...)
```

`relais.py` :

```python
#!/usr/bin/env python3
"""Relais : une petite API de webhooks, corrigée (solution de référence du banc).

C'est la cible du projet final du cours DevSecOps : à toi de trouver ses failles
avec les outils du cours, puis de les corriger. Ne la déploie jamais telle quelle.

    GET  /sante              -> {"statut": "ok"}
    POST /comptes            -> crée un compte {"nom": ..., "mot_de_passe": ...}
    GET  /jeton              -> un jeton d'accès pour un webhook
    POST /import             -> importe des webhooks (liste JSON)
"""

import hashlib
import json
import secrets
from http.server import BaseHTTPRequestHandler, HTTPServer

COMPTES: dict[str, str] = {}
WEBHOOKS: list = []


def hacher(mot_de_passe: str) -> str:
    # Corrigé : PBKDF2 (lent exprès), avec un sel aléatoire gardé avec le hachage
    sel = secrets.token_bytes(16)
    empreinte = hashlib.pbkdf2_hmac("sha256", mot_de_passe.encode(), sel, 600_000)
    return sel.hex() + ":" + empreinte.hex()


def nouveau_jeton() -> str:
    # Corrigé : secrets, prévu pour produire des secrets imprévisibles
    return secrets.token_hex(16)


def importer(donnees: bytes) -> list:
    # Corrigé : JSON ne crée que des données, jamais du code
    webhooks = json.loads(donnees)
    if not isinstance(webhooks, list):
        raise ValueError("une liste de webhooks est attendue")
    return webhooks


class Handler(BaseHTTPRequestHandler):
    def _send(self, status: int, body: object) -> None:
        payload = json.dumps(body, ensure_ascii=False).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.end_headers()
        self.wfile.write(payload)

    def _corps(self) -> bytes:
        return self.rfile.read(int(self.headers.get("Content-Length", 0)))

    def do_GET(self) -> None:  # noqa: N802
        if self.path == "/sante":
            self._send(200, {"statut": "ok"})
        elif self.path == "/jeton":
            self._send(200, {"jeton": nouveau_jeton()})
        else:
            self._send(404, {"erreur": "route inconnue"})

    def do_POST(self) -> None:  # noqa: N802
        if self.path == "/comptes":
            compte = json.loads(self._corps())
            COMPTES[compte["nom"]] = hacher(compte["mot_de_passe"])
            self._send(201, {"nom": compte["nom"]})
        elif self.path == "/import":
            WEBHOOKS.extend(importer(self._corps()))
            self._send(200, {"webhooks": len(WEBHOOKS)})
        else:
            self._send(404, {"erreur": "route inconnue"})


if __name__ == "__main__":
    HTTPServer(("0.0.0.0", 8000), Handler).serve_forever()
```

`requirements.txt` :

```
# Dépendances de Relais, à jour (solution de référence du banc)
urllib3==2.8.0
Jinja2==3.1.6
```

`Dockerfile` :

```dockerfile
# Dockerfile durci de Relais (solution de référence du banc)
FROM python:3.12-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt \
 && useradd --system --uid 10001 relais
COPY relais.py .
USER 10001
EXPOSE 8000
HEALTHCHECK --interval=10s --timeout=3s CMD ["python3", "-c", "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8000/sante')"]
CMD ["python3", "relais.py"]
```

`securite.sh` :

```bash
#!/usr/bin/env bash
# Les barrières de sécurité de Relais (solution de référence du banc)
set -uo pipefail
cd "$(dirname "$0")"
# shellcheck source=/dev/null
source ./outils.sh
echecs=0
barriere() {
  local nom="$1"; shift
  if "$@" > /dev/null 2>&1; then echo "✔ $nom"; else echo "✘ $nom"; echecs=$((echecs + 1)); fi
}
barriere "Gitleaks : aucun secret dans l'historique" gitleaks git --redact --no-banner .
barriere "Trivy : dépendances sans faille HIGH ni CRITICAL" trivy fs --quiet --scanners vuln --severity HIGH,CRITICAL --exit-code 1 requirements.txt
barriere "Semgrep : aucune faille connue dans le code" semgrep scan --config semgrep/regles.yml --metrics=off --error --quiet relais.py
barriere "Hadolint : Dockerfile propre" hadolint Dockerfile
barriere "Trivy : configuration sans faille HIGH ni CRITICAL" trivy config --quiet --severity HIGH,CRITICAL --exit-code 1 .
barriere "Trivy : image sans faille critique corrigeable" trivy image --quiet --scanners vuln --severity CRITICAL --ignore-unfixed --exit-code 1 relais:1.0.0
if [ "$echecs" -gt 0 ]; then echo "$echecs barrière(s) en échec"; exit 1; fi
echo "toutes les barrières sont vertes"
```
