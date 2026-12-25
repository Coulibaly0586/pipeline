"""Extrait des étapes du cours les fichiers que l'élève écrit lui-même.

Le banc ne contient AUCUNE solution en dur : il copie les blocs de code du
cours, comme le ferait un élève. Si une étape du cours est fausse, le banc
échoue. C'est tout l'intérêt.
"""

from __future__ import annotations

from pathlib import Path

CHAPTERS = Path(__file__).resolve().parent.parent / "courses" / "docker-dca" / "chapters"


def fenced(path: Path) -> list[tuple[str, str]]:
    """Les blocs de code d'un fichier Markdown : [(langage, contenu), ...]."""
    blocks: list[tuple[str, str]] = []
    lang: str | None = None
    lines: list[str] = []
    for line in path.read_text(encoding="utf-8").splitlines():
        if line.startswith("```"):
            if lang is None:
                lang, lines = line[3:].strip(), []
            else:
                blocks.append((lang, "\n".join(lines) + "\n"))
                lang = None
        elif lang is not None:
            lines.append(line)
    return blocks


def block(step: str, lang: str, index: int = 0) -> str:
    """Le n-ième bloc d'un langage donné, dans « chapitre/steps/étape.md »."""
    found = [body for blang, body in fenced(CHAPTERS / step) if blang == lang]
    if index >= len(found):
        raise LookupError(f"{step} : pas de bloc {lang!r} numéro {index}")
    return found[index]


def compose35(compose34: str) -> str:
    """Applique au Compose du chapitre 34 les remplacements décrits au chapitre 35.

    L'étape 35 ne montre que les lignes qui changent : on reprend son bloc
    environment de Strapi tel quel, et on remplace les autres valeurs en dur
    par les variables qu'elle indique.
    """
    step = block("35-variables-env/steps/02-interpolation.md", "yaml")
    strapi_env = step.split("  strapi:\n", 1)[1].split("    environment:\n", 1)[1].split("    labels:\n", 1)[0]

    head, rest = compose34.split("  strapi:\n", 1)
    strapi, tail = rest.split("\n  nextjs:\n", 1)
    before_env, after_env = strapi.split("    environment:\n", 1)
    after_env = after_env[after_env.index("    volumes:\n"):]
    strapi = before_env + "    environment:\n" + strapi_env + after_env
    out = head + "  strapi:\n" + strapi + "\n  nextjs:\n" + tail

    for old, new in [
        ("POSTGRES_DB: nourri", "POSTGRES_DB: ${POSTGRES_DB}"),
        ("POSTGRES_USER: nourri", "POSTGRES_USER: ${POSTGRES_USER}"),
        ("POSTGRES_PASSWORD: nourri", "POSTGRES_PASSWORD: ${POSTGRES_PASSWORD}"),
        ("image: nourri-strapi:1.0.0", "image: ${REGISTRY}/nourri-strapi:${STRAPI_TAG}"),
        ("image: nourri-nextjs:1.0.0", "image: ${REGISTRY}/nourri-nextjs:${NEXTJS_TAG}"),
        ("Host(`strapi.nourri.localhost`)", "Host(`${STRAPI_DOMAIN}`)"),
        ("Host(`nourri.localhost`)", "Host(`${DOMAIN}`)"),
        ("NEXT_PUBLIC_SITE_URL: https://nourri.localhost", "NEXT_PUBLIC_SITE_URL: https://${DOMAIN}"),
    ]:
        if old not in out:
            raise LookupError(f"chapitre 35 : « {old} » introuvable dans le Compose du chapitre 34")
        out = out.replace(old, new)
    return out


def compose34(compose33: str) -> str:
    """Applique au Compose du chapitre 33 les deux ajouts du chapitre 34."""
    healthcheck = block("34-depends-on-healthchecks/steps/01-healthcheck.md", "yaml")
    depends = block("34-depends-on-healthchecks/steps/02-condition.md", "yaml")
    anchor = "          memory: 512M      # cgroups (chapitre 08)\n"
    simple = "    depends_on:\n      - postgres\n"
    if anchor not in compose33 or simple not in compose33:
        raise LookupError("chapitre 34 : le Compose du chapitre 33 a changé, adapter bench/extract.py")
    return compose33.replace(anchor, anchor + healthcheck, 1).replace(simple, depends, 1)


def extract(dest: Path) -> list[str]:
    """Écrit tous les fichiers du banc dans dest, en fins de ligne LF."""
    c33 = block("33-compose-stack-nourri/steps/01-compose.md", "yaml")
    c34 = compose34(c33)
    files = {
        # Module 2 : images
        "next.config.mjs": block("13-multi-stage-build/steps/01-mode-standalone.md", "js"),
        "nextjs.dockerignore": block("10-dockerfile-instructions/steps/02-dockerignore.md", ""),
        "nextjs.Dockerfile": block("13-multi-stage-build/steps/02-dockerfile-multi-stage.md", "dockerfile"),
        "strapi.dockerignore": block("14-dockerfile-strapi/steps/01-dockerignore.md", ""),
        "entrypoint.sh": block("14-dockerfile-strapi/steps/02-entrypoint.md", "sh"),
        "strapi.Dockerfile": block("14-dockerfile-strapi/steps/03-dockerfile.md", "dockerfile"),
        # Module 5 : Traefik
        "traefik.yml": block("29-bind-mounts/steps/01-config.md", "yaml", 0),
        "tls.yml": block("29-bind-mounts/steps/01-config.md", "yaml", 1),
        "gen-certs.sh": block("29-bind-mounts/steps/02-certificat.md", "sh"),
        # Module 6 : Compose
        "compose32.yml": block("32-compose-syntaxe/steps/01-fichier.md", "yaml"),
        "compose33.yml": c33,
        "compose34.yml": c34,
        "compose35.yml": compose35(c34),
        "env.example": block("35-variables-env/steps/01-env.md", "bash"),
        "gen-env.sh": block("35-variables-env/steps/01-env.md", "sh"),
        "gitignore": block("35-variables-env/steps/01-env.md", ""),
    }
    dest.mkdir(parents=True, exist_ok=True)
    for name, content in files.items():
        (dest / name).write_bytes(content.encode("utf-8"))
    return sorted(files)


if __name__ == "__main__":
    import sys

    print("\n".join(extract(Path(sys.argv[1]))))
