---
title: Corriger le code avec un patch
points: 40
checks:
  - name: "Semgrep ne trouve plus rien (barrière de CI)"
    run: |-
      source ./outils.sh && semgrep scan --config semgrep/regles.yml --metrics=off --error --quiet app.py > /dev/null
  - name: "La requête SQL est paramétrée"
    run: |-
      grep -c 'WHERE nom = ?", (nom,)' app.py
    expect:
      equals: "1"
  - name: "Le code corrigé est commité"
    run: |-
      git log -1 --format=%s -- app.py
    expect:
      contains: "Corrige"
hints:
  - "git apply --check vérifie qu'un patch s'applique, sans rien modifier."
  - "« patch does not apply » : app.py a été modifié à la main. git checkout app.py le remet dans son état commité."
---

Le correctif est fourni sous forme de **patch**, le format qu'on s'échange en revue de code. Lis-le : les lignes `-` disparaissent, les lignes `+` arrivent. Enregistre-le dans un fichier, vérifie-le, puis applique-le.

```diff
diff --git a/app.py b/app.py
--- a/app.py
+++ b/app.py
@@ -12,6 +12,7 @@ quelle.
 """
 
 import json
+import re
 import sqlite3
 import subprocess
 from http.server import BaseHTTPRequestHandler, HTTPServer
@@ -24,21 +25,25 @@ DB.execute("CREATE TABLE sites (nom TEXT, url TEXT)")
 DB.executemany("INSERT INTO sites VALUES (?, ?)", [("pipeline", "https://example.org"), ("nourri", "https://example.com")])
 
 
+HOTE_VALIDE = re.compile(r"^[A-Za-z0-9.-]{1,253}$")
+
+
 def chercher_site(nom: str) -> list:
-    # FAILLE (chapitre 4) : injection SQL, la saisie est collée dans la requête
-    requete = f"SELECT nom, url FROM sites WHERE nom = '{nom}'"
-    return DB.execute(requete).fetchall()
+    # Corrigé : la valeur est passée en paramètre, jamais collée dans la requête
+    return DB.execute("SELECT nom, url FROM sites WHERE nom = ?", (nom,)).fetchall()
 
 
 def diagnostiquer(hote: str) -> str:
-    # FAILLE (chapitre 4) : injection de commande, le shell interprète la saisie
-    resultat = subprocess.run(f"ping -c 1 {hote}", shell=True, capture_output=True, text=True)
+    # Corrigé : saisie validée, liste d'arguments, pas de shell
+    if not HOTE_VALIDE.match(hote):
+        raise ValueError("nom d'hôte invalide")
+    resultat = subprocess.run(["ping", "-c", "1", hote], capture_output=True, text=True, timeout=5)
     return resultat.stdout
 
 
 def importer(contenu: str) -> list:
-    # FAILLE (chapitre 4) : yaml.load sans chargeur sûr peut exécuter du code
-    return yaml.load(contenu, Loader=yaml.Loader)
+    # Corrigé : safe_load ne construit que des types simples (listes, textes, nombres)
+    return yaml.safe_load(contenu)
 
 
 class Handler(BaseHTTPRequestHandler):
@@ -57,7 +62,12 @@ class Handler(BaseHTTPRequestHandler):
         elif url.path == "/sites":
             self._send(200, chercher_site(params.get("nom", "")))
         elif url.path == "/diagnostic":
-            self._send(200, {"sortie": diagnostiquer(params.get("hote", "localhost"))})
+            try:
+                self._send(200, {"sortie": diagnostiquer(params.get("hote", "localhost"))})
+            except ValueError as erreur:  # saisie refusée : on le dit, sans rien exécuter
+                self._send(400, {"erreur": str(erreur)})
+            except FileNotFoundError:  # ping absent de l'image allégée
+                self._send(503, {"erreur": "ping indisponible"})
         else:
             self._send(404, {"erreur": "introuvable"})
 
```

```bash
cd ~/vigie
nano correctif-sast.diff            # colle le patch
git apply --check correctif-sast.diff && git apply correctif-sast.diff
rm correctif-sast.diff
git diff --stat
source ./outils.sh
semgrep scan --config semgrep/regles.yml --metrics=off --error app.py && echo "SAST : plus rien"
git add app.py semgrep/regles.yml
git commit -m "Corrige les injections SQL et de commande, et le chargement YAML"
```
