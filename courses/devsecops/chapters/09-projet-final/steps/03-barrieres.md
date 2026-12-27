---
title: L'image et les barrières
points: 30
checks:
  - name: "Le Dockerfile passe Hadolint et Trivy (aucune mauvaise configuration HIGH ou CRITICAL)"
    run: |-
      cd ~/relais && source ./outils.sh && hadolint Dockerfile && trivy config --quiet --severity HIGH,CRITICAL --exit-code 1 . > /dev/null && echo propre
    expect:
      equals: "propre"
  - name: "L'image relais:1.0.0 ne tourne pas en root et n'a aucune faille critique corrigeable"
    run: |-
      cd ~/relais && source ./outils.sh && u=$(docker image inspect relais:1.0.0 --format '{{.Config.User}}') && [ -n "$u" ] && [ "$u" != root ] && [ "${u%%:*}" != 0 ] && trivy image --quiet --scanners vuln --severity CRITICAL --ignore-unfixed --exit-code 1 relais:1.0.0 > /dev/null && echo durcie
    expect:
      equals: "durcie"
  - name: "./securite.sh passe, et il couvre secrets, dépendances, code et Dockerfile"
    run: |-
      cd ~/relais && ./securite.sh > rapports/securite.txt 2>&1; echo "code $? outils $(grep -oE 'gitleaks|trivy|semgrep|hadolint' securite.sh | sort -u | wc -l)"
    expect:
      equals: "code 0 outils 4"
hints:
  - "Le Dockerfile durci de Vigie (chapitres 5 et 6) est un bon modèle : image slim, COPY, utilisateur non root, HEALTHCHECK."
  - "securite.sh : une fonction par barrière, un ✔ ou un ✘ par ligne, et un code de sortie non nul si une barrière échoue (chapitre 8)."
---

**Ce qui est attendu :**

- un **Dockerfile** qui passe Hadolint et la configuration de Trivy ;
- une image **`relais:1.0.0`** qui ne tourne pas en root et n'a aucune faille critique corrigeable ;
- un **`securite.sh`**, exécutable, qui enchaîne au moins Gitleaks, Trivy, Semgrep (avec tes règles) et Hadolint, et échoue si une barrière échoue.

✔️ **Projet terminé.** Tu as audité un service que tu ne connaissais pas, trouvé ses failles, y compris celles que le cours n'avait pas montrées, corrigé sans casser, et posé les barrières qui empêchent leur retour : c'est exactement le travail d'un ingénieur DevSecOps. Prochaine étape : le [cours Terraform](/cours/terraform-iac).
