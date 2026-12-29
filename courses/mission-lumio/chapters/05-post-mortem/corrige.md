## La démarche

Le post-mortem se construit à partir de la **main courante** et des fichiers de l'incident : rien de mémoire. Il décrit le système, pas les personnes, et se termine par des actions qu'on pourra vérifier dans un mois.

## Un post-mortem qui tient la route

```markdown
## Résumé
Mardi, de 09:05 à 09:31, Mémo 2.2.0 a affiché des listes de notes vides : il lisait un dossier
hors du volume. Le retour à la 2.1.0 a rétabli le service ; aucune note n'a été perdue.

## Chronologie
- 09:05 Mise en production de Mémo 2.2.0.
- 09:12 Alerte MemoNotesDisparues (critique) : 2 notes au lieu de 6.
- 09:16 Constat : MEMO_DATA_DIR vaut /var/lib/memo, le volume est sur /app/data.
- 09:18 Les 2 notes écrites depuis 09:05 sont copiées dans livrables/notes-incident.json.
- 09:22 Retour à la 2.1.0 : les 6 notes d'avant réapparaissent.
- 09:27 Les 2 notes de ce matin sont réintégrées. L'alerte retombe.
- 11:40 La 2.2.0 est redéployée, chemin fixé dans compose.yaml, avec le garde-fou.

## Impact
Durée : 26 minutes. Les clients voyaient une liste vide.
Notes écrites pendant l'incident : 2
Notes perdues : 0

## Cause racine
La 2.2.0 écrit dans /var/lib/memo ; le volume est monté sur /app/data. La production dépendait
du dossier par défaut de l'image, et rien ne vérifiait au déploiement que les données étaient sur
le volume.

## Ce qui a bien marché
- L'alerte métier (MemoNotesDisparues) a sonné en 7 minutes.
- Les notes de l'incident ont été mises à l'abri avant le retour arrière.

## Actions
- Fixer MEMO_DATA_DIR dans compose.yaml (porteur : astreinte, échéance : fait le jour même)
- Contrôle de santé qui vérifie le volume, et déploiement avec --wait (porteur : astreinte, échéance : fait le jour même)
- Mentionner tout changement de chemin ou de port dans les notes de version (porteur : équipe de développement, échéance : prochaine version)
- Une préproduction avec une copie des données, avant chaque mise en production (porteur : Inès, échéance : fin du trimestre)
```

## Les erreurs fréquentes

- **« L'équipe de développement aurait dû prévenir »** : c'est un reproche, et il n'empêche rien. L'action utile, c'est le garde-fou et la note de version.
- **Des actions vagues** (« être plus vigilant ») : personne ne peut dire, dans un mois, si elles ont été faites.
- **Un impact sans chiffres** : « quelques clients », « peu de temps ». Le post-mortem sert aussi à décider des priorités : il faut des ordres de grandeur.
- **Oublier ce qui a bien marché** : c'est ce qui dit quoi **garder**, l'alerte métier ici.
