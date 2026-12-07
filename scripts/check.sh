#!/usr/bin/env bash
# One definition of "passes", used locally and by CI.
#
#   scripts/check.sh            run every check
#
# Checks: harness links; every skill against the Agent Skills spec; every recipe package with the
# Pi recipes library (when available); each recipe's unit tests; repository hygiene (no RAW or
# photo files, no personal home paths, no agent attribution).
# Needs: python with pytest, skills-ref and each recipe's script requirements; node with
# @introspection-ai/recipes installed in .ci/ for the Pi check (CI does this; locally it is skipped
# with a note when missing).
set -uo pipefail
cd "$(dirname "$0")/.."
fail=0
step() { printf '\n== %s\n' "$1"; }
bad() { printf 'FAIL: %b\n' "$1"; fail=1; }

step "harness links"
scripts/sync-harness-links.sh --check || bad "harness links (run scripts/sync-harness-links.sh)"

step "Agent Skills spec"
if command -v agentskills >/dev/null; then
  for d in recipes/*/skills/*/; do agentskills validate "$d" || bad "skill $d"; done
else
  bad "agentskills not installed (pip install skills-ref)"
fi

step "Pi recipe packages"
if [[ -f .ci/node_modules/@introspection-ai/recipes/package.json ]]; then
  cp scripts/validate-pi.mjs .ci/  # node resolves packages next to the script, so run it from .ci
  (cd .ci && node validate-pi.mjs ../recipes/*/) || bad "Pi recipe package"
else
  echo "skipped: run 'npm install --prefix .ci @introspection-ai/recipes' to enable"
fi

step "unit tests"
for t in recipes/*/tests; do
  [[ -d "$t" ]] || continue
  python -m pytest -q "$t" || bad "tests in $t"
done

step "hygiene"
files=$(git ls-files)
raw=$(echo "$files" | grep -iE '\.(dng|cr2|cr3|nef|arw|raf|rw2|orf|pef|srw|heic|jpe?g|tiff?)$' || true)
[[ -z "$raw" ]] || bad "photo or RAW files committed (use synthetic or consented examples in a reviewed assets folder): $raw"
homes=$(echo "$files" | xargs grep -nIE '(/home/[a-z][a-z0-9_-]+/|/Users/[A-Za-z][A-Za-z0-9_-]+/|[A-Za-z]:\\Users\\[^\\ ]+)' 2>/dev/null | grep -v '^scripts/check.sh:' || true)
[[ -z "$homes" ]] || bad "personal home paths found:\n$homes"
attrib=$(echo "$files" | xargs grep -nIiE '(generated with \[|co-authored-by:.*(claude|codex|copilot|gpt|gemini|cursor|anthropic|openai))' 2>/dev/null | grep -v '^scripts/check.sh:' || true)
[[ -z "$attrib" ]] || bad "agent attribution found (see AGENTS.md section 8):\n$attrib"

echo
if (( fail )); then echo "CHECKS FAILED"; exit 1; fi
echo "ALL CHECKS PASSED"
