#!/usr/bin/env bash
# Contre-test du projet final : pas encore de Dependabot ni de commit du pipeline
set -euo pipefail
git -C ~/memo-obs-ci status --short
