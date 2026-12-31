---
title: Refuser une configuration fausse
points: 30
checks:
  - name: "Une instance sans url : code 2, un message qui dit laquelle, pas de trace"
    run: |-
      f=$(mktemp --suffix=.yaml); printf 'instances:\n  - nom: local\n    url: http://127.0.0.1:8098\n  - nom: oubliee\n' > "$f"; erreur=$(.venv/bin/python memoctl.py inventaire --config "$f" 2>&1 > /dev/null); code=$?; rm -f "$f"; echo "code=$code trace=$(grep -c Traceback <<< "$erreur") instance2=$(grep -cE '2|oubliee' <<< "$erreur")"
    expect:
      matches: '^code=2 trace=0 instance2=[1-9]'
  - name: "Un fichier introuvable : code 2, sans trace"
    run: |-
      erreur=$(.venv/bin/python memoctl.py inventaire --config /nulle/part.yaml 2>&1 > /dev/null); code=$?; echo "code=$code trace=$(grep -c Traceback <<< "$erreur")"
    expect:
      equals: "code=2 trace=0"
  - name: "Le YAML est lu avec yaml.safe_load (jamais yaml.load)"
    run: |-
      echo "$(grep -c 'yaml.safe_load' memoctl.py) $(grep -cE 'yaml\.load\(' memoctl.py)"
    expect:
      matches: '^[1-9][0-9]* 0$'
hints:
  - "Une exception à toi, class ConfigInvalide(Exception), levée par la lecture et attrapée dans main() avec le code 2."
  - "enumerate(instances, start=1) donne le numéro de chaque instance pour le message."
---

Un fichier de configuration écrit à la main finit toujours par être faux. Fais en sorte que memoctl le dise clairement :

- une instance sans `url` (ou sans `nom`) : un message qui dit **laquelle**, et le code **2** ;
- un fichier introuvable ou qui n'est pas du YAML : un message, et le code **2** ;
- jamais de trace Python pour ces cas ;
- le fichier est lu avec `yaml.safe_load`.

```bash
cd ~/memo-py
printf 'instances:\n  - nom: sans-adresse\n' > faux.yaml
.venv/bin/python memoctl.py inventaire --config faux.yaml; echo "code : $?"
.venv/bin/python memoctl.py inventaire --config absent.yaml; echo "code : $?"
rm faux.yaml
```
