## Pourquoi scripter

Une commande tapée une fois, c'est de l'exploitation. Tapée tous les jours, c'est une tâche à **scripter** : elle sera faite de la même façon par tout le monde, relue, versionnée. Dans ce cours, tu construis **memo-ops**, la boîte à outils de l'équipe qui exploite Mémo (l'API de notes du cours Linux) : vérifier sa santé, ajouter des notes, sauvegarder, exporter.

## Anatomie d'un script

```bash
#!/usr/bin/env bash
# infos.sh : l'état de Mémo en un coup d'œil
url="http://127.0.0.1:8097"
echo "Mémo : $url"
```

| Ligne | Rôle |
|---|---|
| `#!/usr/bin/env bash` | le **shebang** : le programme qui exécute le fichier (bash, trouvé dans le `PATH`) |
| `# …` | un commentaire |
| `url="…"` | une **variable** : pas d'espace autour du `=` |
| `"$url"` | sa valeur |

Un script se rend exécutable une fois (`chmod +x infos.sh`), puis se lance par son chemin : `./infos.sh`. Le `./` dit « le fichier d'ici » : le dossier courant n'est pas dans le `PATH`.

## La substitution de commande

`$( … )` exécute une commande et met **sa sortie** à la place :

```bash
heure=$(date +%H:%M)
echo "Il est $heure, Mémo répond : $(curl -s http://127.0.0.1:8097/sante)"
```

## Les guillemets, la règle d'or

Sans guillemets, bash **découpe** une valeur aux espaces et développe les `*`. Avec un dossier `archives du jour` :

```bash
dossier="archives du jour"
mkdir $dossier       # crée TROIS dossiers : archives, du, jour
mkdir "$dossier"     # crée UN dossier : archives du jour
```

La règle : **toujours** `"$variable"` et `"$(commande)"`, sauf si tu sais exactement pourquoi tu t'en passes.

| Guillemets | Effet |
|---|---|
| `"…"` | les variables sont remplacées, rien n'est découpé |
| `'…'` | rien n'est remplacé : le texte tel quel |

## ShellCheck, le relecteur

`shellcheck script.sh` repère les pièges classiques (guillemets oubliés, variables jamais définies…) et donne un code pour chaque avertissement (`SC2086` : guillemets manquants). Un script qui part en production passe ShellCheck sans rien à signaler.
