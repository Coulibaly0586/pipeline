#!/usr/bin/env bash
# Projet final : le paquet installable, les tests pytest, ruff
source "$(dirname "$0")/lib.sh"
cp "$S/pyproject.toml" pyproject.toml
cp "$S/requirements-dev.txt" requirements-dev.txt
mkdir -p tests && cp "$S/tests/"*.py tests/
.venv/bin/pip install -q -e . -r requirements-dev.txt
