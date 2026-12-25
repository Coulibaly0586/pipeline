## Trois failles, une même cause

Les trois failles de Vigie viennent de la même erreur : **faire confiance à une donnée venue de l'extérieur**.

| Faille | Dans Vigie | Ce que peut faire un attaquant | Correction |
|---|---|---|---|
| **Injection SQL** | `f"... WHERE nom = '{nom}'"` | `?nom=' OR '1'='1` lit toute la table | requête **paramétrée** : `execute("... = ?", (nom,))` |
| **Injection de commande** | `subprocess.run(f"ping {hote}", shell=True)` | `?hote=x;cat /etc/passwd` exécute ses commandes | **liste d'arguments**, pas de shell, saisie validée |
| **Désérialisation non sûre** | `yaml.load(..., Loader=yaml.Loader)` | un YAML piégé exécute du code Python | `yaml.safe_load` |

Ces trois familles sont dans le **Top 10 de l'OWASP** (injection, intégrité des données) depuis des années.

## Semgrep

Semgrep cherche des **motifs de code**, pas du texte : `$DB.execute(f"...")` trouve toutes les requêtes construites avec une f-string, quel que soit le nom de la variable.

```yaml
rules:
  - id: mon-identifiant
    languages: [python]
    severity: ERROR
    message: "Pourquoi c'est dangereux, et comment corriger."
    pattern: subprocess.$FONCTION(..., shell=True, ...)
```

| Élément | Sens |
|---|---|
| `$X` | une **métavariable** : n'importe quelle expression |
| `...` | n'importe quoi (arguments, instructions) |
| `pattern-either` | l'un ou l'autre motif |
| `pattern-not` | exclut un cas (par exemple la version sûre) |

Des milliers de règles existent dans le registre de Semgrep ; écrire les tiennes permet de coder les **règles de ton équipe** (« jamais de `yaml.load` chez nous »).

> 💡 Un outil SAST signale des **motifs**, pas des certitudes : il peut y avoir des faux positifs. Chaque résultat se lit, se comprend, puis se corrige ou se justifie.
