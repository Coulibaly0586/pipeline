## La démarche

L'alerte métier a sonné avant que tous les clients s'en aperçoivent. On a d'abord **mis à l'abri** ce qui n'existait qu'à un endroit (les notes de ce matin, dans la couche éphémère du conteneur 2.2.0), puis **rétabli** par un retour arrière, puis **réintégré** les notes. La cause attendra le jalon suivant.

## Ce qui s'est passé

La 2.2.0 écrit dans `/var/lib/memo`, mais le volume est monté sur `/app/data`. Rien n'a été effacé : Mémo regardait simplement **ailleurs**. Ses six notes étaient intactes sur le volume ; celles de ce matin étaient écrites dans le conteneur, et auraient disparu à sa recréation.

## Les commandes

```bash
cd ~/lumio
docker compose exec memo printenv MEMO_DATA_DIR             # /var/lib/memo : pas le volume
mkdir -p livrables
docker compose cp memo:/var/lib/memo/notes.json livrables/notes-incident.json
sed -i 's/^MEMO_VERSION=.*/MEMO_VERSION=2.1.0/' .env
docker compose up -d memo                                     # sans --build : l'image 2.1.0 existe
until curl -sf -o /dev/null http://127.0.0.1:8096/sante; do sleep 2; done
python3 -c "import json; [print(json.dumps({'texte': n['texte']})) for n in json.load(open('livrables/notes-incident.json'))]" |
  while read -r note; do curl -s -o /dev/null -X POST -d "$note" http://127.0.0.1:8096/notes; done
```

## Les erreurs fréquentes

- **Revenir en arrière d'abord** : le conteneur 2.2.0 est recréé, et les notes de ce matin partent avec lui. C'est la perte de données que l'alerte cherchait à éviter.
- **`docker compose up -d --build`** pour revenir à la 2.1.0 : le Dockerfile est celui de la 2.2.0, on reconstruit le bug sous l'étiquette 2.1.0. La vérification « il lit ses notes sur /app/data » le détecte.
- **Copier le fichier de l'incident par-dessus celui du volume** : on écrase les six notes d'avant. On **ajoute**, on ne remplace pas.
- **Une main courante écrite après coup**, de mémoire : les heures sont fausses, et le post-mortem aussi.
