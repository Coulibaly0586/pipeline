"""Solution de référence du projet final Git : ajoute à memo.py la fonction et/ou la commande
rechercher (idempotent : ne touche pas à ce qui est déjà là). Sert aussi à résoudre le conflit."""
import sys

path, *parts = sys.argv[1:]
parts = parts or ["fonction", "commande"]
lines = open(path, encoding="utf-8").read().split("\n")
main = lines.index('if __name__ == "__main__":')

if "fonction" in parts and not any(l.startswith("def rechercher(") for l in lines):
    lines[main:main] = [
        "def rechercher(mot):",
        '    """Les notes qui contiennent le mot (sans tenir compte des majuscules), avec leur numéro."""',
        "    return [(numero, note) for numero, note in enumerate(lister(), 1) if mot.lower() in note.lower()]",
        "",
        "",
    ]
    main = lines.index('if __name__ == "__main__":')

if "commande" in parts and not any('sys.argv[1] == "rechercher"' in l for l in lines):
    first = main + 1
    assert lines[first].startswith("    if "), lines[first]
    lines[first] = "    elif " + lines[first][len("    if "):]
    lines[first:first] = [
        '    if len(sys.argv) > 2 and sys.argv[1] == "rechercher":',
        "        for numero, note in rechercher(\" \".join(sys.argv[2:])):",
        '            print(f"{numero}. {note}")',
    ]

open(path, "w", encoding="utf-8").write("\n".join(lines))
