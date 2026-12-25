---
title: Réécrire le Dockerfile et durcir le Compose
points: 50
checks:
  - name: "Hadolint ne relève plus rien"
    run: |-
      source ./outils.sh && hadolint Dockerfile
  - name: "Trivy ne relève plus de mauvaise configuration HIGH ou CRITICAL"
    run: |-
      source ./outils.sh && trivy config --quiet --severity HIGH,CRITICAL --exit-code 1 . > /dev/null
  - name: "Le Compose passe les règles Semgrep"
    run: |-
      source ./outils.sh && semgrep scan --config semgrep/compose.yml --metrics=off --error --quiet docker-compose.yml > /dev/null
  - name: "Le Compose est valide et le secret vient d'un fichier non versionné"
    run: |-
      docker compose config -q && git check-ignore -q secrets/admin_password.txt && test -s secrets/admin_password.txt
hints:
  - "docker compose config -q valide le fichier sans rien démarrer."
---

Remplace le `Dockerfile` :

```dockerfile
# syntax=docker/dockerfile:1
FROM python:3.13-slim
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY app.py .
RUN useradd --system --uid 10001 vigie
USER 10001
EXPOSE 8000
HEALTHCHECK --interval=30s --timeout=3s CMD ["python", "-c", "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8000/sante', timeout=2)"]
CMD ["python", "app.py"]
```

Remplace le `docker-compose.yml` :

```yaml
services:
  vigie:
    build: .
    image: vigie:1.0.0
    read_only: true
    cap_drop: [ALL]
    security_opt: ["no-new-privileges:true"]
    ports:
      - "127.0.0.1:8000:8000"
    environment:
      ADMIN_PASSWORD_FILE: /run/secrets/admin_password
    secrets: [admin_password]

secrets:
  admin_password:
    file: ./secrets/admin_password.txt
```

Le secret vit dans un fichier, **hors de Git** :

```bash
cd ~/vigie
nano Dockerfile
nano docker-compose.yml
mkdir -p secrets
(umask 077; openssl rand -base64 24 > secrets/admin_password.txt)
echo "secrets/" >> .gitignore
source ./outils.sh
hadolint Dockerfile && echo "Hadolint : rien à signaler"
trivy config --severity HIGH,CRITICAL --exit-code 1 .
semgrep scan --config semgrep/compose.yml --metrics=off --error docker-compose.yml
docker compose config -q && echo "Compose valide"
git add Dockerfile docker-compose.yml semgrep/compose.yml .gitignore
git commit -m "Durcit le Dockerfile et le Compose"
```
