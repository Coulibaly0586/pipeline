#!/usr/bin/env bash
# Jalon 5, l'imprévu : d'abord le réglage sans coupure (un commit), puis la 2.1.0, mesurée (un autre commit)
source "$(dirname "$0")/lib.sh"
deploiement=depot/charts/memo/templates/deployment.yaml

# 1. Le réglage, déployé seul : le pod qui s'arrêtera ensuite aura son preStop
inserer_apres "$deploiement" "  replicas: 1 # Mémo écrit ses notes dans un fichier : un seul écrivain" < "$S/sans-coupure.yaml"
printf '%s\n' '          lifecycle:' '            preStop:' '              exec:' '                command: ["sleep", "5"]' \
  | inserer_apres "$deploiement" "          imagePullPolicy: IfNotPresent"
helm lint depot/charts/memo
git -C depot commit -qam "Mémo : mises à jour sans coupure (maxUnavailable 0, preStop)" && git -C depot push -q
deployer

# 2. La 2.1.0, avec la mesure pendant tout le déploiement
for i in $(seq 1 300); do
  curl -s -o /dev/null -m 2 -w '%{http_code}\n' http://127.0.0.1:8095/sante
  sleep 0.2
done > livrables/mesure-mise-a-jour.txt &
mesure=$!
sleep 5
sed -i 's/^version: "2.0.0"$/version: "2.1.0"/' depot/charts/memo/values.yaml
git -C depot commit -qam "Mémo 2.1.0, en urgence" && git -C depot push -q
deployer
wait "$mesure"
sort livrables/mesure-mise-a-jour.txt | uniq -c
