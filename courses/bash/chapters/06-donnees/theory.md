## jq, l'outil du JSON

Compter les notes avec `grep -o '"texte"' | wc -l` marche… jusqu'au jour où une note contient le mot `"texte"`. Les API parlent JSON : on le lit avec un outil qui le **comprend**, `jq`.

```bash
curl -s http://127.0.0.1:8097/notes | jq 'length'            # le nombre de notes
curl -s http://127.0.0.1:8097/notes | jq -r '.[0].texte'      # le texte de la première (-r : sans guillemets)
curl -s http://127.0.0.1:8097/notes | jq -r '.[-1].date'      # la date de la dernière
curl -s http://127.0.0.1:8097/notes | jq -r '.[].texte'       # tous les textes, un par ligne
```

| Filtre | Sens |
|---|---|
| `.` | tout le document |
| `.[]` | chaque élément d'une liste |
| `.texte` | le champ `texte` |
| `length` | la longueur |
| `map(.texte \| length) \| max` | la longueur du plus long texte |

## Un CSV correct

Un texte qui contient une virgule ou un guillemet casse un CSV fait à la main avec `echo "$date,$texte"`. `jq` sait produire un CSV **échappé** :

```bash
jq -r '.[] | [.date, .texte] | @csv'
```

```text
"2026-12-31T09:14:02+00:00","Acheter du café, du thé"
"2026-12-31T09:15:40+00:00","Il a dit ""bonjour"""
```

Un champ entre guillemets peut contenir des virgules ; un guillemet s'écrit doublé. Tous les tableurs le relisent correctement.

## Fabriquer du JSON

L'inverse est aussi piégeux : `printf '{"texte": "%s"}' "$texte"` produit un JSON **invalide** dès que le texte contient un guillemet. `jq -n --arg` échappe pour toi :

```bash
jq -n --arg texte "$texte" '{texte: $texte}'
```

## Le here-doc

Pour écrire un fichier de plusieurs lignes, avec des variables dedans :

```bash
cat > rapport.md <<EOF
# Rapport du $(date +%F)

- Notes : $nombre
EOF
```

Avec `<<'EOF'` (guillemets autour du mot de fin), **rien** n'est remplacé : pratique pour écrire un script ou une configuration qui contient des `$`.
