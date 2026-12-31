## Décider

```bash
if commande; then
  …
elif autre_commande; then
  …
else
  …
fi
```

`if` ne teste pas une « condition » : il lance une **commande** et regarde son code de sortie (0 = vrai). Les tests sont donc des commandes :

| Test | Pour |
|---|---|
| `[[ -f "$fichier" ]]` | un fichier existe (`-d` : un dossier, `-x` : exécutable) |
| `[[ -z "$texte" ]]` | une chaîne est vide (`-n` : non vide) |
| `[[ "$a" == "$b" ]]` | deux chaînes sont égales |
| `[[ "$ligne" == \#* ]]` | une chaîne commence par `#` (motif) |
| `(( temps >= 500 ))` | une comparaison de **nombres entiers** |

`[[ ]]` est la version moderne de `[ ]` : plus tolérante avec les variables vides. `(( ))` fait de l'arithmétique entière : bash ne connaît pas les nombres à virgule (on les convertit avant, avec `awk`).

## case : plusieurs cas

```bash
case "$commande" in
  sante)       verifier ;;
  ajouter|a)   ajouter "$2" ;;
  *)           echo "commande inconnue" >&2; exit 2 ;;
esac
```

## Répéter

```bash
for note in "Café" "Réunion jeudi"; do        # sur une liste
  echo "$note"
done

for fichier in sauvegardes/*.json; do        # sur des fichiers
  echo "$fichier"
done
```

## Lire un fichier ligne à ligne

C'est **la** boucle à connaître par cœur :

```bash
while IFS= read -r ligne; do
  echo "lu : $ligne"
done < notes.txt
```

| Morceau | Sans lui |
|---|---|
| `IFS=` | les espaces de début et de fin de ligne disparaissent |
| `-r` | les `\` sont interprétés et disparaissent |
| `< notes.txt` à la fin | (un `cat notes.txt \| while …` lance la boucle dans un sous-shell : ses variables, un compteur par exemple, sont perdues à la sortie) |

Le piège du `for ligne in $(cat notes.txt)` : il découpe aux **espaces**, pas aux lignes. Une note de trois mots devient trois tours de boucle.

## Une sonde à trois états

Les outils de supervision (Nagios, Icinga, et les « exporters » de Prometheus après eux) ont popularisé une convention simple : une sonde affiche son verdict et renvoie un code.

| Verdict | Code |
|---|---|
| `OK` | 0 |
| `ATTENTION` | 1 |
| `CRITIQUE` | 2 |
