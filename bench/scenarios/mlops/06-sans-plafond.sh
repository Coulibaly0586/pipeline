#!/usr/bin/env bash
# Contre-test : le schéma sans plafond de revenu laisse passer la faute de saisie (11 800 000 F CFA)
source "$(dirname "$0")/lib.sh"
sed -i 's/pa.Check.in_range(1, 5_000_000)),$/pa.Check.gt(0)),/' entrainement/valider.py
grep -q '"revenu_mensuel_fcfa": pa.Column(int, pa.Check.gt(0))' entrainement/valider.py
