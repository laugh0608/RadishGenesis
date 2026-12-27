#!/bin/sh
set -eu
cd "$(dirname "$0")/.."
if [ "$#" -eq 0 ]; then
  bash .radish-layout/check.sh --audit
fi
exec python3 -B scripts/check_repo.py "$@"
