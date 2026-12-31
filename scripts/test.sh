#!/bin/sh
# Runs every test in this repository. Needs only Python 3.8 or newer.
#   ./scripts/test.sh
set -eu
cd "$(dirname "$0")/.."
export PYTHONDONTWRITEBYTECODE=1

for script in \
  scripts/state.py \
  skills/forecast-valuation/scripts/build_model.py \
  skills/investor-deck/scripts/build_deck.py \
  skills/launch-kit/scripts/check_kit.py
do
  echo "== $script"
  python3 "$script" --self-test
done

echo "== forecast model against an independent calculation (about a minute)"
python3 skills/forecast-valuation/tests/test_build_model.py
