---
title: Donner un nom au registre
points: 10
checks:
  - name: "registry.nourri.local pointe vers cette machine (127.0.0.1)"
    run: |-
      getent hosts registry.nourri.local | awk '{print $1}'
    expect:
      equals: "127.0.0.1"
hints:
  - "Si l'adresse est bizarre (ff02::2, ::1…), ta ligne a été collée au bout de la précédente : ouvre /etc/hosts et remets-la sur sa propre ligne."
  - "Sur les autres machines clientes, la ligne est « IP_VM registry.nourri.local »."
---

Un certificat se délivre pour un **nom**, pas pour `localhost`. Pour la formation, un nom local suffit :

```bash
printf '\n127.0.0.1 registry.nourri.local\n' | sudo tee -a /etc/hosts
getent hosts registry.nourri.local      # 127.0.0.1  registry.nourri.local
```

> ⚠️ Le `\n` en tête n'est pas décoratif : si `/etc/hosts` ne se termine pas par un retour à la ligne, un simple `echo … >> /etc/hosts` colle la nouvelle entrée au bout de la dernière ligne, et le nom pointe vers une mauvaise adresse. Une ligne vide en trop, elle, ne gêne personne.

En entreprise, ce serait un vrai enregistrement DNS (`registry.entreprise.fr`) et un certificat signé par l'autorité interne ou par Let's Encrypt.
