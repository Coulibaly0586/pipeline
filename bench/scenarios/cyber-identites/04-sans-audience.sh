#!/usr/bin/env bash
# Contre-test : le destinataire du jeton n'est pas vérifié (l'étape doit être refusée)
source "$(dirname "$0")/lib.sh"
run_block 04-oidc/steps/01-connexion.md bash 0
cp "$S/connexion.py" .
sed 's/audience="api-dossiers",/audience=None,/; s/options={/options={"verify_aud": False, /' "$S/jeton.py" > jeton.py
grep -q 'verify_aud' jeton.py
