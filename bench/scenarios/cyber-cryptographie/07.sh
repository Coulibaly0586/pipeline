#!/usr/bin/env bash
# Chapitre 7 : ML-KEM, le groupe hybride de TLS, l'inventaire
source "$(dirname "$0")/lib.sh"
E=07-post-quantique/steps
run_block $E/01-mlkem.md bash 0
brute() { ./labo python -c "
import subprocess, sys
der = subprocess.run(['openssl', 'pkey', '-pubin', '-in', sys.argv[1], '-outform', 'DER'], capture_output=True, check=True).stdout
print(len(der) - int(sys.argv[2]))" "$1" "$2"; }
printf 'x25519: %s\nmlkem768: %s\n' "$(brute cles/lagune.pub 12)" "$(brute cles/lagune-pq.pub 22)" > postquantique/tailles.txt      # sans l'en-tête DER
run_block $E/01-mlkem.md bash 2
cp "$S/migration.csv" "$S/note.md" postquantique/
