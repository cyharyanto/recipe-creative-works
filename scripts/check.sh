#!/usr/bin/env bash
# One definition of "passes", used locally and by CI.
#
#   scripts/check.sh                         run every check
#   CHECK_BASE=origin/main scripts/check.sh  also check commit messages since that base (CI does this)
#
# Checks: harness links; every skill against the Agent Skills spec; every recipe package with the
# Pi recipes library; each recipe's unit tests; repository hygiene (no photo, RAW, sidecar or
# Photoshop files, no personal home paths, no agent attribution in files or commit messages).
# Needs: python with pytest, skills-ref and each recipe's script requirements; for the Pi check,
# `npm ci --prefix tools` (skipped with a note when missing).
set -uo pipefail
cd "$(dirname "$0")/.."
fail=0
step() { printf '\n== %s\n' "$1"; }
bad() { printf 'FAIL: %s\n' "$1"; [[ -z "${2:-}" ]] || printf '%s\n' "$2"; fail=1; }   # details printed literally

# Attribution pattern, assembled from parts so this file's own text never matches it.
CO='co-author''ed-by:'; GEN='generated with'' \['
TOOLS='(claude|codex|copilot|gpt|gemini|cursor|anthropic|openai)'
ATTRIBUTION="(${GEN}|${CO}.*${TOOLS})"
PHOTO_EXT='dng|cr2|cr3|nef|arw|raf|rw2|orf|pef|srw|3fr|iiq|x3f|heic|jpe?g|tiff?|psd|psb|xmp|dop|pp3|webp'
ROOT='/ro''ot/'   # assembled, like the attribution pattern, so this line never matches itself
HOME_PATH="(/home/[a-z][a-z0-9_-]*/|/Users/[A-Za-z][A-Za-z0-9_-]*/|${ROOT}|[A-Za-z]:\\\\Users\\\\[^\\\\ ]+)"

step "harness links"
scripts/sync-harness-links.sh --check || bad "harness links (run scripts/sync-harness-links.sh)"

step "Agent Skills spec"
if command -v agentskills >/dev/null; then
  for d in recipes/*/skills/*/; do agentskills validate "$d" || bad "skill $d"; done
else
  bad "agentskills not installed (pip install skills-ref)"
fi

step "Pi recipe packages"
if [[ -f tools/node_modules/@introspection-ai/recipes/package.json ]]; then
  node tools/validate-pi.mjs recipes/*/ || bad "Pi recipe package"
else
  echo "skipped: run 'npm ci --prefix tools' to enable"
fi

step "unit tests"
for t in recipes/*/tests; do
  [[ -d "$t" ]] || continue
  python -m pytest -q "$t" || bad "tests in $t"
done

step "hygiene"
photos=$(git ls-files | grep -iE "\.(${PHOTO_EXT})$" || true)
[[ -z "$photos" ]] || bad "photo, RAW, sidecar or Photoshop files committed (use synthetic or consented examples, reviewed):" "$photos"
homes=$(git grep -nIE "$HOME_PATH" -- . ':!tools/package-lock.json' || true)
[[ -z "$homes" ]] || bad "personal home paths found:" "$homes"
attrib=$(git grep -nIiE "$ATTRIBUTION" || true)
[[ -z "$attrib" ]] || bad "agent attribution found in files (see AGENTS.md section 8):" "$attrib"
if [[ -n "${CHECK_BASE:-}" ]]; then
  if ! git rev-parse --verify -q "${CHECK_BASE}^{commit}" >/dev/null; then
    bad "CHECK_BASE '${CHECK_BASE}' is not a known commit; cannot check commit messages"
  fi
  msgs=$(git log --format='%h %B' "${CHECK_BASE}..HEAD" 2>/dev/null | grep -iE "$ATTRIBUTION" || true)
  [[ -z "$msgs" ]] || bad "agent attribution found in commit messages since ${CHECK_BASE}:" "$msgs"
fi

echo
if (( fail )); then echo "CHECKS FAILED"; exit 1; fi
echo "ALL CHECKS PASSED"
