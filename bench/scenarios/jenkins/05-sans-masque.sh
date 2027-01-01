#!/usr/bin/env bash
# Contre-test : le jeton recopié en clair dans le Jenkinsfile (la vérification du masquage doit échouer)
source "$(dirname "$0")/lib.sh"
set -a; . ./.env; set +a
sed "s#sh 'echo \"publication avec le jeton \$JETON\"'#sh 'echo \"publication avec le jeton $MEMO_JETON\"'#" "$S/Jenkinsfile-04" > memo/Jenkinsfile
grep -q "$MEMO_JETON" memo/Jenkinsfile
git -C memo add -A && git -C memo commit -qm "Le jeton en clair (exprès)" && git -C memo push -q git://127.0.0.1:9418/memo.git main
./outils/lancer.sh memo > /dev/null
