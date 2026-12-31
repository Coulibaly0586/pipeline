## Le cahier des charges

L'équipe ne veut plus retenir six scripts : elle veut **une commande**, comme `git` ou `docker`, avec des sous-commandes.

```text
memo-ops aide                      l'aide, avec la liste des sous-commandes
memo-ops sante [att] [crit]        la sonde à trois états
memo-ops ajouter "texte"           ajoute une note
memo-ops importer <fichier>        importe un fichier de notes
memo-ops sauvegarder               sauvegarde (verrou, nettoyage garanti)
memo-ops exporter                  le CSV, sur la sortie standard
memo-ops rapport                   le rapport du jour
```

Une sous-commande inconnue (ou aucune) : l'aide sur la sortie d'erreur, et le code **2**. Le code de sortie de chaque sous-commande est **celui du script** qu'elle lance : `memo-ops sante` renvoie toujours 0, 1 ou 2.

## Comment on s'y prend

- `memo-ops` est un script **aiguilleur** : un `case` sur `$1`, puis il lance le bon script de `outils/` avec le reste des arguments (`shift`, puis `"$@"`) ;
- il trouve `outils/` depuis son propre emplacement, **même installé ailleurs** : un lien symbolique dans `~/.local/bin` pointe vers le vrai fichier, et `readlink -f "$0"` donne ce vrai fichier ;
- `exec` remplace l'aiguilleur par le script lancé : le code de sortie est naturellement le sien.

## Tester un script

`bats` (*Bash Automated Testing System*) écrit des tests comme ceci :

```bash
@test "une sous-commande inconnue renvoie le code 2" {
  run ./memo-ops nimporte-quoi
  [ "$status" -eq 2 ]
}

@test "l'export commence par l'en-tête" {
  run ./memo-ops exporter
  [ "$status" -eq 0 ]
  [ "${lines[0]}" = "date,texte" ]
}
```

`run` lance la commande et range son code dans `$status`, sa sortie dans `$output` et `${lines[@]}`. Un test qui échoue dit lequel, et pourquoi. Avec des tests, on peut remanier `memo-ops` sans crainte : s'ils passent, le comportement n'a pas changé.

## Installer dans le PATH

Une commande se lance par son nom si son dossier est dans le `PATH`. Le dossier des commandes personnelles, sans `sudo`, est `~/.local/bin` : on y met un **lien** vers `memo-ops` (le script reste dans `~/memo-bash`, une mise à jour suffit), et on s'assure que `~/.local/bin` est dans le `PATH`.
