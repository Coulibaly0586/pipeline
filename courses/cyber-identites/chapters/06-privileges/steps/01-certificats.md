---
title: Des accès SSH qui expirent tout seuls
points: 40
checks:
  - name: "Mariam obtient un certificat, et entre sur le bastion comme exploitation"
    run: |-
      t=$(mktemp -d -p .); trap 'rm -rf "$t"' EXIT
      cp -r emettre.sh ssh donnees outils "$t/"
      ./enligne sh -c "cd $t && sh emettre.sh mariam exploitation 5 'essai du cours' > /dev/null && sh outils/ssh.sh ssh/mariam exploitation id -un"
    expect:
      equals: "exploitation"
  - name: "Le même certificat n'ouvre ni consultation, ni root"
    run: |-
      t=$(mktemp -d -p .); trap 'rm -rf "$t"' EXIT
      cp -r emettre.sh ssh donnees outils "$t/"
      ./enligne sh -c "cd $t && sh emettre.sh mariam exploitation 5 'essai du cours' > /dev/null && for u in consultation root; do sh outils/ssh.sh ssh/mariam \$u id -un 2> /dev/null || echo refusé; done" | xargs
    expect:
      equals: "refusé refusé"
  - name: "Trop long, sans motif, ou pour un compte non éligible : aucun certificat"
    run: |-
      t=$(mktemp -d -p .); trap 'rm -rf "$t"' EXIT
      cp -r emettre.sh ssh donnees outils "$t/"; rm -f "$t"/ssh/*-cert.pub; cp ssh/mariam.pub "$t/ssh/koffi.pub"
      ./labo sh -c "cd $t && for a in 'mariam exploitation 90 motif' 'mariam exploitation 0 motif' 'koffi exploitation 10 motif' 'mariam root 10 motif'; do sh emettre.sh \$a > /dev/null 2>&1 && echo émis || echo refusé; done; sh emettre.sh mariam exploitation 10 '' > /dev/null 2>&1 && echo émis || echo refusé; ls ssh | grep -c cert" | xargs
    expect:
      equals: "refusé refusé refusé refusé refusé 0"
  - name: "Un certificat expiré, pourtant bien signé, n'ouvre plus rien"
    run: |-
      t=$(mktemp -d -p .); trap 'rm -rf "$t"' EXIT
      cp -r ssh outils "$t/"
      ./enligne sh -c "cd $t && a=\$(mktemp) && cat ssh/autorite > \$a && ssh-keygen -q -s \$a -I mariam -n exploitation -V -2h:-1h ssh/mariam.pub && { sh outils/ssh.sh ssh/mariam exploitation id -un 2> /dev/null || echo expiré; }"
    expect:
      equals: "expiré"
  - name: "ssh/emissions.csv garde la trace : qui, quoi, combien de temps, pourquoi"
    run: |-
      python3 - <<'PY'
      import csv
      r = list(csv.DictReader(open("ssh/emissions.csv", encoding="utf-8")))
      print(len(r) > 0 and all(x["compte"] and x["principal"] and 1 <= int(x["minutes"]) <= 60 and x["motif"].strip() for x in r))
      PY
    expect:
      equals: "True"
hints:
  - "Refuser : [ -n \"$max\" ] || { echo \"REFUSÉ : …\" >&2; exit 1; }"
  - "ssh-keygen -q -s \"$autorite\" -I \"$compte\" -n \"$principal\" -V \"-1m:+${minutes}m\" -z \"$numero\" \"ssh/$compte.pub\" écrit ssh/$compte-cert.pub."
  - "Permission denied (publickey) : docker logs identites-bastion dit pourquoi. As-tu copié autorite.pub dans bastion/etc, puis relancé le bastion ?"
---

Crée l'autorité, et la clé de Mariam. Le serveur reçoit seulement la partie **publique** de l'autorité :

```bash
cd ~/identites-akwaba && mkdir -p ssh && chmod 700 ssh
./labo sh -c 'for c in autorite mariam; do [ -f ssh/$c ] || ssh-keygen -q -t ed25519 -N "" -C $c -f ssh/$c; done; ls ssh'
cp ssh/autorite.pub bastion/etc/autorite.pub
docker compose up -d --build --force-recreate bastion
```

**À toi** : complète `emettre.sh`. Les comptes éligibles et leur durée maximale sont dans `donnees/eligibles.csv`.

```bash
#!/bin/sh
# Émet un certificat SSH de courte durée : ./labo sh emettre.sh COMPTE PRINCIPAL MINUTES "MOTIF"
set -eu
compte=$1 principal=$2 minutes=$3 motif=$4
case $compte in *[!a-z0-9-]*|'') echo "REFUSÉ : nom de compte invalide" >&2; exit 1;; esac
case $minutes in *[!0-9]*|'') echo "REFUSÉ : durée invalide" >&2; exit 1;; esac

max=$(awk -F, -v c="$compte" -v p="$principal" 'NR > 1 && $1 == c && $2 == p { print $3 }' donnees/eligibles.csv)
# à toi : refuser si max est vide : ce compte n'a pas droit à ce principal
# à toi : refuser si minutes dépasse max, ou vaut 0
# à toi : refuser un motif vide

autorite=$(mktemp); trap 'rm -f "$autorite"' EXIT      # une copie que ssh-keygen accepte, effacée à la fin
cat ssh/autorite > "$autorite"
numero=$(date +%s)
# à toi : signer ssh/$compte.pub avec ssh-keygen -s : identité -I, principal -n, validité -V de -1m à +minutes, numéro -z
[ -s ssh/emissions.csv ] || echo "numero,date,compte,principal,minutes,motif" > ssh/emissions.csv
printf '%s,%s,%s,%s,%s,"%s"\n' "$numero" "$(date -u +%FT%TZ)" "$compte" "$principal" "$minutes" "$(printf %s "$motif" | tr '"\n' "' ")" >> ssh/emissions.csv
echo "certificat $numero : $compte devient $principal pendant $minutes minutes"
```

```bash
cd ~/identites-akwaba
./labo sh emettre.sh mariam exploitation 30 "ticket 42 : rendez-vous bloqué"
./labo ssh-keygen -L -f ssh/mariam-cert.pub
./enligne sh outils/ssh.sh ssh/mariam exploitation id
docker logs identites-bastion 2>&1 | grep 'Accepted certificate' | tail -n 1
```

Sur le serveur, tout le monde est `exploitation`. Mais le journal dit que c'était **Mariam**, avec quel numéro de certificat. Et personne n'aura d'accès à retirer : il s'éteint seul.
