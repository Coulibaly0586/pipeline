---
title: Les corrections
points: 40
checks:
  - name: "Le scan de l'historique est vert : la fuite connue est documentée comme révoquée, avec sa date"
    run: |-
      cd ~/relais && source ./outils.sh && gitleaks git --redact --no-banner . > /dev/null 2>&1 && grep -Eic '^#.*révoqu.*[0-9]{4}-[0-9]{2}-[0-9]{2}' .gitleaksignore
    expect:
      gt: 0
  - name: "Plus aucune faille HIGH ou CRITICAL dans les dépendances, versions épinglées"
    run: |-
      cd ~/relais && source ./outils.sh && trivy fs --quiet --scanners vuln --severity HIGH,CRITICAL --exit-code 1 requirements.txt > /dev/null && grep -vE '^\s*(#|$)' requirements.txt | grep -vc '=='
    expect:
      equals: "0"
  - name: "Tes règles Semgrep ne trouvent plus rien dans relais.py"
    run: |-
      cd ~/relais && source ./outils.sh && semgrep scan --config semgrep/regles.yml --metrics=off --error --quiet relais.py > /dev/null && echo propre
    expect:
      equals: "propre"
  - name: "Le service rend toujours ses services : jeton de 32 caractères, import JSON, mots de passe plus en MD5"
    run: |-
      cd ~/relais && python3 -c "import hashlib, relais; print(len(relais.nouveau_jeton()) >= 32, relais.importer(b'[{\"url\": \"https://exemple.org\"}]') == [{'url': 'https://exemple.org'}], relais.hacher('secret') != hashlib.md5(b'secret').hexdigest())"
    expect:
      equals: "True True True"
  - name: "Les corrections sont commitées"
    run: |-
      cd ~/relais && git status --porcelain relais.py requirements.txt .gitleaksignore | wc -l
    expect:
      equals: "0"
hints:
  - "importer doit lire du JSON : json.loads ne crée que des données, jamais du code."
  - "Pour un mot de passe : hashlib.pbkdf2_hmac (ou scrypt) avec un sel aléatoire, et le sel gardé avec le hachage."
  - "Pour un jeton : le module secrets (secrets.token_hex(16) donne 32 caractères)."
  - "Une clé fuitée se révoque d'abord ; .gitleaksignore la documente ensuite (chapitre 2)."
---

**Ce qui est attendu :**

- la clé fuitée **documentée** dans `.gitleaksignore` (révoquée, avec la date) : le scan de l'historique passe ;
- des dépendances **sans faille HIGH ni CRITICAL**, toujours épinglées exactement ;
- un `relais.py` sur lequel **tes** règles ne trouvent plus rien ;
- un service qui fonctionne toujours : `nouveau_jeton()` donne au moins 32 caractères, `importer()` lit du **JSON**, `hacher()` n'utilise plus MD5 ;
- des corrections commitées.
