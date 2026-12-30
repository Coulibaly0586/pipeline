#!/usr/bin/env bats
# tests/memo-ops.bats : à lancer depuis ~/memo-bash

@test "aide : code 0, toutes les sous-commandes" {
  run ./memo-ops aide
  [ "$status" -eq 0 ]
  [[ "$output" == *sauvegarder* ]]
}

@test "sous-commande inconnue : code 2" {
  run ./memo-ops nimporte-quoi
  [ "$status" -eq 2 ]
}

@test "sante, seuils larges : OK" {
  run ./memo-ops sante 100000 200000
  [ "$status" -eq 0 ]
  [[ "$output" == OK* ]]
}

@test "sante, seuils à 0 : CRITIQUE" {
  run ./memo-ops sante 0 0
  [ "$status" -eq 2 ]
}

@test "sauvegarde, Mémo injoignable : code 1" {
  MEMO_URL=http://127.0.0.1:9 run ./memo-ops sauvegarder
  [ "$status" -eq 1 ]
}

@test "export : l'en-tête du CSV" {
  run ./memo-ops exporter
  [ "$status" -eq 0 ]
  [ "${lines[0]}" = "date,texte" ]
}
