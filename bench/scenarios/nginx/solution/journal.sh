#!/usr/bin/env bash
# journal.sh : résume le journal d'accès du proxy (une ligne par code de réponse, puis le temps moyen)
set -euo pipefail
cd "$(dirname "$0")/.."
docker compose logs --no-log-prefix proxy 2> /dev/null | grep '^{' | python3 -c "
import collections, json, sys
codes, durees = collections.Counter(), []
for ligne in sys.stdin:
    try:
        d = json.loads(ligne)
    except ValueError:
        continue
    codes[d['statut']] += 1
    durees.append(d['duree'])
for code, n in sorted(codes.items()):
    print(f'{code} : {n}')
print(f'temps moyen : {sum(durees) / len(durees):.3f} s' if durees else 'temps moyen : 0 s')
"
