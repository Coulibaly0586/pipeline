"""Solution de référence du projet final Git : ajoute à memo.py la fonction et/ou la commande
modifier (idempotent : ne touche pas à ce qui est déjà là). Sert aussi à résoudre le conflit."""
import sys

path, *parts = sys.argv[1:]
parts = parts or ["fonction", "commande"]
lines = open(path, encoding="utf-8").read().split("\n")
main = lines.index('if __name__ == "__main__":')

if "fonction" in parts and not any(l.startswith("def modifier(") for l in lines):
    lines[main:main] = [
        "def modifier(numero, texte):",
        '    """Remplace le texte de la note numéro `numero` (à partir de 1)."""',
        "    notes = lister()",
        "    if not 1 <= numero <= len(notes):",
        '        sys.exit(f"Pas de note numéro {numero}")',
        "    notes[numero - 1] = texte",
        '    CARNET.write_text("".join(note + chr(10) for note in notes), encoding="utf-8")',
        "",
        "",
    ]
    main = lines.index('if __name__ == "__main__":')

if "commande" in parts and not any('sys.argv[1] == "modifier"' in l for l in lines):
    first = main + 1
    assert lines[first].startswith("    if "), lines[first]
    lines[first] = "    elif " + lines[first][len("    if "):]
    lines[first:first] = [
        '    if len(sys.argv) > 3 and sys.argv[1] == "modifier":',
        '        modifier(int(sys.argv[2]), " ".join(sys.argv[3:]))',
    ]

open(path, "w", encoding="utf-8").write("\n".join(lines))
