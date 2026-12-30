"""Le banc ne rejoue que les parcours touchés par une modification (bench/selection.py)."""

import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / "bench"))

from selection import cours_du_banc, selection  # noqa: E402

COURS = cours_du_banc()


def test_la_liste_des_parcours_vient_du_banc() -> None:
    assert {"docker-dca", "vault", "mission-lumio"} <= set(COURS)


def test_un_cours_modifie_ne_rejoue_que_lui() -> None:
    assert selection(["courses/vault/chapters/01-coffre/theory.md"], COURS) == ["vault"]
    assert selection(["bench/scenarios/sre/01.sh", "bench/plans/git.yaml"], COURS) == ["git", "sre"]


def test_un_projet_partage_rejoue_les_cours_qui_l_utilisent() -> None:
    choisis = selection(["projets/obs-memo/memo.py"], COURS)
    assert {"observabilite", "mission-lumio", "mission-noteo"} <= set(choisis)
    assert "vault" not in choisis and "terraform-iac" not in choisis


def test_le_moteur_du_banc_rejoue_tout() -> None:
    for f in ("bench/run.py", "cli/pipeline.py", "lab/cloud-init.yaml", "backend/app/checks.py", ".github/workflows/bench.yml"):
        assert selection([f], COURS) == COURS, f


def test_le_blog_et_le_reste_ne_rejouent_rien() -> None:
    assert selection(["courses/blog/un-article.md", "courses/glossaire.yaml", "frontend/app/page.tsx", "docs/blog.md"], COURS) == []


def test_git_ne_selectionne_pas_gitops() -> None:
    # Dans le workflow, contains() sur une liste JSON compare des éléments entiers
    assert selection(["courses/git/chapters/06-rebase/theory.md"], COURS) == ["git"]
