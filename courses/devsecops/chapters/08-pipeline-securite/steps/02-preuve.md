---
title: Prouver que le pipeline bloque une faille
points: 30
checks:
  - name: "Le pipeline a été vu en échec sur une faille réintroduite"
    run: |-
      grep -c "barrière(s) en échec" rapports/preuve-echec.txt
    expect:
      gt: 0
  - name: "C'est bien la barrière du code qui l'a arrêtée"
    run: |-
      grep "Semgrep" rapports/preuve-echec.txt | grep -c '^✘'
    expect:
      equals: "1"
  - name: "La faille a été retirée : app.py est revenu à sa version corrigée"
    run: |-
      git diff --quiet -- app.py && grep -c "yaml.safe_load" app.py
    expect:
      equals: "1"
hints:
  - "git checkout -- app.py annule tes modifications non commitées du fichier."
---

Un contrôle qui n'a jamais échoué n'a jamais rien prouvé. Réintroduis volontairement une faille :

```bash
cd ~/vigie
sed -i 's/yaml.safe_load(contenu)/yaml.load(contenu, Loader=yaml.Loader)/' app.py
git diff app.py
./securite.sh | tee rapports/preuve-echec.txt
echo "code de sortie : ${PIPESTATUS[0]}"     # 1 : la CI s'arrêterait ici
```

Remets le code corrigé :

```bash
git checkout -- app.py
./securite.sh                                 # de nouveau tout vert
```

✔️ **Fin du cours DevSecOps.** Vigie est passée de « secret dans l'historique, dépendance critique, trois injections, image root à 18 000 failles » à sept barrières vertes, une image durcie, un SBOM signé et un pipeline qui bloque toute régression. Prochaine étape : le faire tourner à chaque pull request avec le cours **CI/CD GitHub Actions**.
