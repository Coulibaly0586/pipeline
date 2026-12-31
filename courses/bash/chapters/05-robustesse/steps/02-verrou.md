---
title: Une seule sauvegarde à la fois
points: 35
checks:
  - name: "Verrou déjà pris : la sauvegarde abandonne (code non nul), avec un message clair"
    run: |-
      ( flock 9; sleep 4 ) 9> /tmp/memo-sauvegarde.lock & sleep 1; sortie=$(./outils/sauvegarder.sh 2>&1); code=$?; wait; echo "code=$code"; echo "$sortie" | grep -ci "déjà en cours"
    expect:
      matches: '^code=[1-9][0-9]*\n[1-9]'
  - name: "Verrou libre : la sauvegarde passe"
    run: |-
      ./outils/sauvegarder.sh > /dev/null 2>&1; echo "code=$?"
    expect:
      equals: "code=0"
  - name: "Le verrou est rendu même quand la sauvegarde échoue"
    run: |-
      MEMO_URL=http://127.0.0.1:9 ./outils/sauvegarder.sh > /dev/null 2>&1; ./outils/sauvegarder.sh > /dev/null 2>&1; echo "code=$?"
    expect:
      equals: "code=0"
hints:
  - "exec 9> /tmp/memo-sauvegarde.lock ouvre le fichier du verrou sur le descripteur 9 ; flock -n 9 le prend, ou échoue tout de suite."
  - "Le message doit contenir « déjà en cours »."
---

Protège `outils/sauvegarder.sh` contre les exécutions simultanées :

- le verrou est le fichier `/tmp/memo-sauvegarde.lock` (ce chemin exact : la vérification le prend elle-même) ;
- si une autre sauvegarde le tient : `mourir "une sauvegarde est déjà en cours"` (code non nul) ;
- sinon, la sauvegarde se fait normalement.

Simule une sauvegarde qui traîne, dans un second terminal, puis lance la tienne :

```bash
# terminal 1 : prend le verrou pendant 30 secondes
flock /tmp/memo-sauvegarde.lock sleep 30

# terminal 2
cd ~/memo-bash
./outils/sauvegarder.sh; echo "code : $?"
```

Puis relance-la une fois le premier terminal revenu : elle passe.
