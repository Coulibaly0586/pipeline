"""Schémas Excalidraw : chaque image citée dans un cours existe, chaque source a son export SVG."""

import re
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
PUBLIC = REPO / "frontend" / "public"
IMAGE = re.compile(r"!\[([^\]]*)\]\((/schemas/[^)\s]+\.svg)\)")


def _citations() -> list[tuple[Path, str, str]]:
    return [
        (f, alt, chemin)
        for f in sorted((REPO / "courses").rglob("*.md"))
        for alt, chemin in IMAGE.findall(f.read_text(encoding="utf-8"))
    ]


def test_chaque_schema_cite_existe_et_a_un_texte_alternatif() -> None:
    citations = _citations()
    assert len(citations) >= 16
    manquants = [f"{f.relative_to(REPO)} → {chemin}" for f, _, chemin in citations if not (PUBLIC / chemin.lstrip("/")).is_file()]
    assert manquants == []
    sans_texte = [f"{f.relative_to(REPO)} → {chemin}" for f, alt, chemin in citations if len(alt.strip()) < 20]
    assert sans_texte == []  # le résumé du schéma : légende et texte des lecteurs d'écran


def test_chaque_source_excalidraw_a_son_export() -> None:
    sources = sorted((REPO / "courses").glob("*/schemas/*.excalidraw"))
    assert sources
    sans_export = [
        str(s.relative_to(REPO))
        for s in sources
        if not (PUBLIC / "schemas" / s.parent.parent.name / f"{s.stem}.svg").is_file()
    ]
    assert sans_export == []  # node scripts/schemas/exporter.mjs, depuis frontend/


def test_les_svg_embarquent_la_police_manuscrite() -> None:
    for svg in (PUBLIC / "schemas").rglob("*.svg"):
        assert "Excalifont" in svg.read_text(encoding="utf-8"), svg.name
