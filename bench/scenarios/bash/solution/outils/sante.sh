#!/usr/bin/env bash
# sante.sh [attention_ms] [critique_ms] : OK (0), ATTENTION (1) ou CRITIQUE (2)
# shellcheck source=outils/lib.sh
source "$(dirname "$0")/lib.sh"

attention="${1:-500}"
critique="${2:-1000}"

if ! temps=$(curl -o /dev/null -sf -w '%{time_total}' "$(memo_url)/sante"); then
  echo "CRITIQUE Mémo injoignable"
  exit 2
fi
ms=$(awk -v t="$temps" 'BEGIN { printf "%d", t * 1000 }')

if (( ms >= critique )); then
  echo "CRITIQUE $ms ms"
  exit 2
elif (( ms >= attention )); then
  echo "ATTENTION $ms ms"
  exit 1
fi
echo "OK $ms ms"
