## RPO et RTO

Deux chiffres résument une reprise après sinistre :

- le **RPO** (*Recovery Point Objective*) : **combien de données on perd**, exprimé en temps. C'est l'écart entre la dernière donnée écrite avant le sinistre et la dernière donnée récupérée ;
- le **RTO** (*Recovery Time Objective*) : **combien de temps le service reste coupé**, du sinistre au retour du service.

« Objective », parce qu'on les fixe à l'avance (« pas plus d'une heure de données perdues ») et qu'on organise les sauvegardes pour les tenir. Après un incident, on mesure le **RPO réel** et le **RTO réel**, et on les compare aux objectifs.

## Mesurer le RPO réel

Il faut deux heures, et des preuves pour chacune :

1. **la dernière écriture avant le sinistre** : c'est ce que les clients ont cru enregistrer. Les journaux de l'application, ou ceux de l'hébergeur, la donnent ;
2. **la dernière écriture récupérée** : dans la base reconstruite, la donnée la plus récente.

```sql
SELECT max(cree_le) FROM notes;
SELECT timestamptz '2026-12-30 14:28:30+00' - max(cree_le) AS rpo FROM notes;
```

Le RPO réel n'a aucune raison d'être égal à la fréquence des sauvegardes : ici, le trou dans les archives WAL l'a fait remonter bien avant l'incendie.

## Pourquoi la reprise s'est arrêtée là

Les journaux de la reprise le disent :

```bash
docker compose logs db | grep -E 'restored log file|redo done|new timeline'
```

Le dernier `restored log file` donne le dernier segment rejoué ; le suivant est celui qui manque dans le bucket ; le journal de l'hébergeur dit pourquoi il manque. Trois preuves concordantes, et l'explication tient en une phrase.

## Prévenir les utilisateurs

Un message de perte de données se lit par des enseignants, pas par des administrateurs :

- **ce qui est perdu**, avec des heures précises : « les notes saisies hier entre 9 h 58 et 14 h 28 » ;
- **ce qu'ils doivent faire** : les ressaisir, et comment repérer lesquelles ;
- **ce qui ne l'est pas** : tout ce qui est antérieur est intact ;
- **pas de jargon** : ni WAL, ni segment, ni `pg_` quoi que ce soit ;
- pas de promesse qu'on ne peut pas tenir.

Les heures sont en UTC dans les journaux ; dans le message, on les donne à l'heure des écoles, en le précisant.
