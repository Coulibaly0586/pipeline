## La démarche

On construit le récit sur des faits horodatés (journal de l'hébergeur, main courante), on chiffre l'impact avec les mesures des jalons 3 et 4, et on cherche les causes dans ce que le système permettait. Chaque cause devient une action vérifiable ; la plus importante est écrite tout de suite : le vérificateur de sauvegardes.

## Un post-mortem possible

```markdown
# Post-mortem : perte du serveur bm-ardoise-01

## Résumé
Hier à 14:37 UTC, un incendie chez l'hébergeur a détruit le serveur de production d'Ardoise.
La base a été reconstruite depuis le bucket hors site ; les notes saisies entre 09:58 et 14:28 UTC
sont perdues. Le service est rétabli depuis ce matin.

## Chronologie
- avant-hier 02:04 UTC : dump quotidien réussi (le dernier utilisable).
- hier 02:03 UTC : disque des sauvegardes plein ; le dump de la nuit est tronqué, le cron rend « code 0 ».
- hier 02:31 UTC : sauvegarde de base (pg_basebackup) complète.
- hier 11:58 UTC : rclone échoue sur le segment 000000010000000000000004, sans nouvelle tentative.
- hier 14:28 UTC : dernière écriture de l'application.
- hier 14:37 UTC : incendie, serveur détruit.
- aujourd'hui 09:05 : début de la reprise ; 09:20 inventaire ; 09:32 base reconstruite ; 09:41 base vérifiée.

## Impact
- RPO réel : 4 h 29 min (notes du jour entre 09:58 et 14:28 UTC perdues, trois établissements).
- RTO réel : 19 h (de l'incendie à la base vérifiée) ; RTO technique mesuré : 14 s.

## Causes
- Le dump tronqué (disque plein) a été accepté : le script vérifiait le code de retour, pas le fichier.
- Un segment de WAL a manqué : la synchronisation ne réessayait pas, et ses échecs n'alertaient personne.
- La restauration n'avait jamais été jouée : la documentation (PostgreSQL 16, « le dernier dump suffit ») était fausse.

## Ce qui a bien marché
- La sauvegarde de base et l'archivage continu ont sauvé la matinée.
- Les sommes de contrôle ont prouvé que le bucket est resté intact pendant la reprise.

## Actions
- Lancer outils/verifier-sauvegardes.sh chaque nuit, avec alerte en cas d'échec (porteur : Karim, échéance : 15 janvier)
- Faire réessayer la synchronisation des WAL, et alerter au premier échec (porteur : Karim, échéance : 15 janvier)
- Restaurer chaque mois avec restaurer.sh dans un projet neuf, et noter la durée (porteur : l'astreinte, échéance : 1er février)
- Remplacer le LISEZMOI par livrables/procedure.md, relue à chaque exercice (porteur : Karim, échéance : 31 janvier)
- Surveiller l'espace disque des sauvegardes (porteur : Karim, échéance : 15 janvier)
```

## Le vérificateur

```bash
#!/usr/bin/env bash
# verifier-sauvegardes.sh <dossier> : vérifie un bucket de sauvegardes sans rien y modifier
set -uo pipefail
dossier="$(cd "${1:?usage : verifier-sauvegardes.sh <dossier>}" && pwd)"
problemes=0
ko() { echo "KO  $*"; problemes=$(( problemes + 1 )); }

while IFS= read -r ligne; do
  case "$ligne" in *": OK") ;; *) ko "somme de contrôle : ${ligne#./}" ;; esac
done < <(cd "$dossier" && sha256sum -c SHA256SUMS 2> /dev/null)

version=$(tar -xzOf "$dossier/base/base.tar.gz" PG_VERSION)
for f in "$dossier"/quotidien/*.dump; do
  docker run --rm -v "$dossier:/bucket:ro" "postgres:$version-alpine" \
    pg_restore -f /dev/null "/bucket/quotidien/$(basename "$f")" > /dev/null 2>&1 \
    || ko "dump illisible ou tronqué : $(basename "$f")"
done

precedent=""
for f in $(ls "$dossier/wal" | grep -E '^[0-9A-F]{24}$' | sort); do
  n=$(( 16#${f:8:8} * 256 + 16#${f:16:8} ))
  if [ -n "$precedent" ]; then
    for (( m = precedent + 1; m < n; m++ )); do
      ko "segment de WAL manquant : $(printf '%s%08X%08X' "${f:0:8}" $(( m / 256 )) $(( m % 256 )))"
    done
  fi
  precedent=$n
done

[ "$problemes" -eq 0 ] || { echo "$problemes problème(s)" >&2; exit 1; }
echo "sauvegardes vérifiées"
```

Sur ce bucket :

```text
KO  somme de contrôle : wal/000000010000000000000004: FAILED open or read
KO  dump illisible ou tronqué : ardoise-<veille>.dump
KO  segment de WAL manquant : 000000010000000000000004
3 problème(s)
```

## Les erreurs fréquentes

- **« L'incendie » comme seule cause** : rien à changer, donc rien n'est appris. L'incendie était imprévisible ; la perte de 4 h 30 de données, elle, était prévisible depuis des mois.
- **Des actions floues** (« mieux surveiller les sauvegardes ») : on ne peut pas dire si elles sont faites. Une action se vérifie.
- **Un vérificateur qui s'arrête au premier problème** (`set -e`) : on corrige le dump, et on découvre le trou dans les WAL le jour de la prochaine catastrophe.
- **Nommer Julien** dans les causes : il n'est plus là, et le système qui a permis ces erreurs, lui, est toujours en place.
