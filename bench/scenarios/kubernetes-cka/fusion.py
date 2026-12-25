"""Applique au Deployment les extraits YAML que l'élève ajoute à la main (chapitres 4 et 5)."""
import sys
import textwrap

import yaml

chemin, cible = sys.argv[1], sys.argv[2]
extrait = yaml.safe_load(textwrap.dedent(sys.stdin.read()))
with open(chemin, encoding="utf-8") as f:
    doc = yaml.safe_load(f)
noeud = {
    "spec": doc["spec"],
    "template": doc["spec"]["template"]["spec"],
    "container": doc["spec"]["template"]["spec"]["containers"][0],
}[cible]
if cible == "spec":
    extrait = extrait["spec"]
noeud.update(extrait)
with open(chemin, "w", encoding="utf-8") as f:
    yaml.safe_dump(doc, f, sort_keys=False, allow_unicode=True)
