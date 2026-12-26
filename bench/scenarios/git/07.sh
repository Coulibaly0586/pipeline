#!/usr/bin/env bash
# Chapitre 7 : un dépôt distant nu, une collègue, un pull
source "$(dirname "$0")/lib.sh"
git init -q --bare ~/depots/memo.git
git remote add origin ~/depots/memo.git
git push -q -u origin main

git clone -q ~/depots/memo.git ~/collegue/memo
(
  cd ~/collegue/memo
  git config user.name "Camille"
  git config user.email "camille@exemple.fr"
  eval "$(block 07-depot-distant/steps/02-collegue.md bash 1 | grep '^printf ')"
  git commit -qam "README : ajouter les contributeurs"
  git push -q
)

git fetch -q
[ "$(git rev-list --count main..origin/main)" = "1" ]
git pull -q
grep -q "Camille" README.md
