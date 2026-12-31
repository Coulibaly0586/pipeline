## La démarche

Deux heures, chacune avec sa preuve : la dernière écriture avant l'incendie (journal de l'hébergeur, ligne « app » : 14 h 28 min 30 s UTC), et la dernière note récupérée (`max(cree_le)` : 9 h 58 min 48 s UTC). L'écart est le RPO réel.

## La mesure

```bash
cd ~/ardoise
derniere=$(grep ' app ' journal-hebergeur.txt | cut -c1-23)
docker compose exec -T db psql -U postgres -d ardoise -c "SELECT max(cree_le), timestamptz '$derniere' - max(cree_le) AS rpo FROM notes"
```

```text
          max           |   rpo
------------------------+----------
 <hier> 09:58:48+00     | 04:29:42
```

## Un fichier perte.md possible

```markdown
# Ce qui est perdu

- Dernière écriture avant l'incendie : hier, 14:28:30 UTC (journal de l'hébergeur, ligne « app »).
- Dernière note récupérée : hier, 09:58:48 UTC.
- RPO réel : 4 h 29 min 42 s (objectif implicite : quelques minutes, avec l'archivage continu).

## Pourquoi

La reprise a rejoué le segment 000000010000000000000003, puis a demandé 000000010000000000000004,
absent du bucket : rclone a échoué sur ce fichier hier à 11:58:31 UTC, sans nouvelle tentative
(journal de l'hébergeur). Le segment 000000010000000000000005, présent, est inutilisable : le WAL se
rejoue dans l'ordre, sans trou.

Pour perdre moins : vérifier chaque jour que les archives WAL sont continues, et alerter au premier trou.
```

## Un message aux écoles possible

```markdown
Objet : Ardoise est de retour : notes à ressaisir

Bonjour,

Hier après-midi, un incendie chez notre hébergeur a détruit le serveur d'Ardoise. Le service est rétabli.

Les notes saisies hier entre 10 h 58 et 15 h 28 (heure de Paris ; 9 h 58 et 14 h 28 UTC) n'ont
pas pu être récupérées. Merci de les ressaisir. Tout ce qui a été saisi avant hier 10 h 58 est intact.

Pour toute question : support@ardoise.example, ou Karim Diallo au 01 23 45 67 89.

Toutes nos excuses pour la gêne occasionnée.
L'équipe Ardoise
```

## Les erreurs fréquentes

- **Annoncer « une journée perdue »**, parce que le dernier dump utilisable date de l'avant-veille : c'est faux dans les deux sens. On a récupéré la matinée grâce aux WAL, et on a perdu bien plus que « quelques minutes ».
- **Prendre l'heure de l'incendie (14 h 37) comme fin de la perte**, sans regarder la dernière écriture : acceptable dans le message (c'est une borne sûre), mais le RPO se mesure sur des données réelles.
- **Un message plein de jargon** (« segment de WAL manquant ») : les écoles doivent savoir quoi ressaisir, pas pourquoi.
