#!/usr/bin/env bash
# verifier.sh : Mémo va-t-il bien ? (code 0 : oui, 1 : non)
# shellcheck source=outils/lib.sh
source "$(dirname "$0")/lib.sh"

url=$(memo_url)
curl -sf -o /dev/null "$url/sante" || mourir "Mémo injoignable : $url"
echo "Mémo répond"
