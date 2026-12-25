---
title: Préparer la boîte à outils
points: 40
checks:
  - name: "outils.sh définit les six outils du cours"
    run: |-
      source ./outils.sh && for o in gitleaks trivy semgrep hadolint syft cosign; do type "$o" > /dev/null || exit 1; done
  - name: "Les versions sont épinglées (aucune image en :latest)"
    run: |-
      grep -oE '[a-z0-9./-]+:[A-Za-z0-9._-]+' outils.sh | grep -E 'trivy|gitleaks|semgrep|hadolint|syft|cosign' | grep -c ':latest'
    expect:
      equals: "0"
  - name: "Gitleaks répond, avec la version du cours"
    run: |-
      source ./outils.sh && gitleaks version
    expect:
      contains: "8.30.1"
hints:
  - "source ./outils.sh charge les fonctions dans TON shell : à refaire dans chaque nouveau terminal."
  - "--user évite que les rapports écrits par les conteneurs appartiennent à root dans ton dossier."
---

Les six outils tournent en **conteneurs**, en versions **épinglées** : tout le monde a exactement les mêmes résultats, et rien n'est installé sur la machine. Crée `~/vigie/outils.sh` :

```bash
# Les outils DevSecOps du cours, en conteneurs et en versions épinglées.
# À charger dans chaque terminal : source ./outils.sh
_moi=(--user "$(id -u):$(id -g)" -e HOME=/tmp)
_socket=(-v /var/run/docker.sock:/var/run/docker.sock --group-add "$(stat -c %g /var/run/docker.sock)")

gitleaks() { docker run --rm "${_moi[@]}" -v "$PWD:/src" -w /src zricethezav/gitleaks:v8.30.1 "$@"; }
semgrep()  { docker run --rm "${_moi[@]}" -v "$PWD:/src" -w /src semgrep/semgrep:1.189.0 semgrep "$@"; }
hadolint() { docker run --rm -i -v "$PWD:/src" -w /src hadolint/hadolint:v2.16.1 hadolint "$@"; }
trivy() {
  mkdir -p "$HOME/.cache/trivy"
  docker run --rm "${_moi[@]}" "${_socket[@]}" -v "$HOME/.cache/trivy:/tmp/.cache/trivy" \
    -v "$PWD:/src" -w /src aquasec/trivy:0.77.0 --cache-dir /tmp/.cache/trivy "$@"
}
# Images minimales dont /tmp est réservé à root : --tmpfs leur en donne un, en mémoire et ouvert à tous (1777)
syft()   { docker run --rm "${_moi[@]}" --tmpfs /tmp:mode=1777 "${_socket[@]}" -v "$PWD:/src" -w /src anchore/syft:v1.57.2 "$@"; }
cosign() { docker run --rm -i "${_moi[@]}" --tmpfs /tmp:mode=1777 -e COSIGN_PASSWORD -v "$PWD:/src" -w /src ghcr.io/sigstore/cosign/cosign:v3.1.7 "$@"; }
```

```bash
cd ~/vigie
nano outils.sh
source ./outils.sh
gitleaks version
trivy --version | head -1
semgrep --version
git add outils.sh && git commit -m "Boîte à outils DevSecOps, versions épinglées"
```

Le premier lancement de chaque outil télécharge son image : compte quelques minutes.
