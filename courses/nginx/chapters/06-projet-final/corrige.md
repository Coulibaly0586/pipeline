## La démarche

Deux groupes complets, un seul fichier qui désigne l'actif, et un script qui ne bascule qu'après avoir vérifié la cible, puis vérifie le résultat. Le rechargement de nginx fait le reste : les requêtes en cours finissent sur l'ancien groupe, les nouvelles partent vers le nouveau.

## Le script de bascule

```bash
#!/usr/bin/env bash
# basculer.sh <bleu|vert> : bascule le trafic de Mémo vers un groupe, sans coupure
set -euo pipefail
cd "$(dirname "$0")"
groupe="${1:-}"
case "$groupe" in
  bleu) instances="memo1 memo2 memo3"; version=2.0.0 ;;
  vert) instances="memo-vert1 memo-vert2 memo-vert3"; version=2.1.0 ;;
  *) echo "usage : $0 bleu|vert" >&2; exit 2 ;;
esac

# 1. Jamais vers un groupe en panne
for i in $instances; do
  docker compose exec -T proxy wget -qO- -T 3 "http://$i:8080/sante" > /dev/null 2>&1 \
    || { echo "refus : $i ne répond pas, le trafic reste où il est" >&2; exit 1; }
done

# 2 et 3. Écrire, tester, revenir en arrière si le test échoue
cp nginx/actif.inc nginx/actif.inc.avant
echo "map \$host \$actif { default memo_$groupe; }" > nginx/actif.inc
if ! docker compose exec -T proxy nginx -t > /dev/null 2>&1; then
  cp nginx/actif.inc.avant nginx/actif.inc
  echo "refus : configuration invalide, rien n'a changé" >&2
  exit 1
fi

# 4. Recharger, sans couper
docker compose exec -T proxy nginx -s reload
sleep 1

# 5. Vérifier
servie=$(curl -s http://127.0.0.1:8090/api/sante | python3 -c "import json, sys; print(json.load(sys.stdin)['version'])")
[ "$servie" = "$version" ] || { echo "attention : version servie $servie, attendue $version" >&2; exit 1; }
echo "trafic sur $groupe ($version)"
```

## Les erreurs fréquentes

- **`proxy_pass http://$actif/;`** avec un `/` final : avec une variable, nginx n'enlève pas `/api/` du chemin, il envoie `/` pour toutes les requêtes. D'où le `rewrite`.
- **`restart` au lieu de `reload`** : le redémarrage coupe les connexions en cours, la mesure montre des erreurs.
- **Basculer sans vérifier la cible** : un groupe vert pas encore démarré, et tout le trafic part vers des 502.
- **Arrêter le bleu tout de suite après la bascule** : plus de retour arrière en une seconde. On le garde jusqu'à être sûr du vert.
