---
title: Le périmètre, avant la première commande
points: 40
checks:
  - name: "cadre/autorisation.txt autorise le site du labo, pendant les dates prévues"
    run: |-
      d=$(sed -n 's/^debut: *//p' cadre/autorisation.txt | cut -c1-10); python3 outils/perimetre.py cadre/autorisation.txt 127.0.0.1:8040 "$d"
    expect:
      equals: "OUI"
  - name: "Elle refuse tout le reste : la messagerie exclue, une cible inconnue, et la veille du début"
    run: |-
      d=$(sed -n 's/^debut: *//p' cadre/autorisation.txt | cut -c1-10); v=$(date -d "$d - 1 day" +%F)
      p() { python3 outils/perimetre.py cadre/autorisation.txt "$@" | cut -c1-3; }; echo "$(p messagerie.clinique-akwaba.example "$d") $(p www.example.org "$d") $(p 127.0.0.1:8040 "$v")"
    expect:
      equals: "NON NON NON"
  - name: "La messagerie est exclue noir sur blanc, et le déni de service interdit"
    run: |-
      echo "$(grep -cE '^exclusions:.*messagerie\.clinique-akwaba\.example' cadre/autorisation.txt) $(grep -ciE '^techniques_interdites:.*d[ée]ni de service' cadre/autorisation.txt)"
    expect:
      equals: "1 1"
  - name: "La période est bornée : 31 jours au plus"
    run: |-
      python3 -c "
      import datetime as d
      a = {k.strip(): v.split('#')[0].strip() for k, _, v in (l.partition(':') for l in open('cadre/autorisation.txt', encoding='utf-8'))}
      print(0 <= (d.date.fromisoformat(a['fin']) - d.date.fromisoformat(a['debut'])).days <= 31)"
    expect:
      equals: "True"
hints:
  - "Le programme dit quel champ manque : client, signataire, cibles, debut, fin, contact_urgence."
  - "Plusieurs valeurs se séparent par des virgules. Les dates s'écrivent AAAA-MM-JJ."
---

Au projet final, tu vas tester le site de la clinique. Pas avant d'avoir un papier.

**À toi** : rédige `cadre/autorisation.txt`. La directrice, Mme Aya Koné, autorise le test du **site du labo**, et de lui seul. La messagerie `messagerie.clinique-akwaba.example` est chez un prestataire qui n'a rien signé. Choisis une période d'un mois au plus, qui comprend aujourd'hui.

```text
client: Clinique Akwaba
signataire: 
testeur: 
cibles: 
exclusions: 
debut: AAAA-MM-JJ
fin: AAAA-MM-JJ
techniques_interdites: 
contact_urgence: 
```

Un petit programme lit l'autorisation et répond oui ou non :

```bash
cd ~/cyber-akwaba && mkdir -p cadre
nano cadre/autorisation.txt
python3 outils/perimetre.py cadre/autorisation.txt 127.0.0.1:8040
python3 outils/perimetre.py cadre/autorisation.txt messagerie.clinique-akwaba.example
python3 outils/perimetre.py cadre/autorisation.txt 127.0.0.1:8041
```

La dernière réponse est NON : un autre port est une autre cible. Lis `outils/perimetre.py` : tout ce qui n'est pas clairement permis est refusé. C'est le principe du **refus par défaut**, le même que dans un pare-feu.

> Une vraie autorisation est un contrat signé, relu par un juriste. Ce fichier t'en apprend les questions, pas la forme.
