#!/usr/bin/env bash
# Projet final : memo-ops, ses tests bats, installé dans ~/.local/bin
source "$(dirname "$0")/lib.sh"
command -v bats > /dev/null || sudo apt-get install -y -qq bats > /dev/null
install -m 755 "$S/memo-ops" memo-ops
mkdir -p tests && cp "$S/tests/memo-ops.bats" tests/
mkdir -p ~/.local/bin
ln -sf "$HOME/memo-bash/memo-ops" ~/.local/bin/memo-ops
grep -qs '.local/bin' ~/.bashrc || echo 'export PATH="$HOME/.local/bin:$PATH"' >> ~/.bashrc
