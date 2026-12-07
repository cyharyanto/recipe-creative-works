#!/usr/bin/env bash
# Regenerate harness compatibility links from the canonical layout.
#
# Canonical:  AGENTS.md                                  (agent instructions)
#             recipes/<recipe>/skills/<skill>/SKILL.md   (Agent Skills)
# Links:      CLAUDE.md -> AGENTS.md
#             .claude/skills/<skill> -> ../../recipes/<recipe>/skills/<skill>
#             .agents/skills/<skill> -> ../../recipes/<recipe>/skills/<skill>
#
# Only symlinks are created or removed here; canonical files are never touched.
# Usage: scripts/sync-harness-links.sh [--check]   (--check: report problems, change nothing)
set -euo pipefail
cd "$(dirname "$0")/.."

CHECK=0; [[ "${1:-}" == "--check" ]] && CHECK=1
HARNESS_SKILL_DIRS=(.claude/skills .agents/skills)
problems=0

want_link() {  # want_link <link-path> <relative-target>
  local link="$1" target="$2"
  if [[ -L "$link" && "$(readlink "$link")" == "$target" ]]; then return; fi
  if [[ -e "$link" && ! -L "$link" ]]; then
    echo "ERROR: $link exists and is not a symlink; refusing to replace it" >&2; problems=1; return
  fi
  if (( CHECK )); then echo "MISSING/WRONG: $link -> $target"; problems=1; return; fi
  mkdir -p "$(dirname "$link")"
  ln -sfn "$target" "$link"; echo "linked $link -> $target"
}

want_link CLAUDE.md AGENTS.md

declare -A seen=()
for skill_md in recipes/*/skills/*/SKILL.md; do
  [[ -e "$skill_md" ]] || continue
  skill_dir="$(dirname "$skill_md")"; skill="$(basename "$skill_dir")"
  if [[ -n "${seen[$skill]:-}" ]]; then
    echo "ERROR: skill name '$skill' is used by both ${seen[$skill]} and $skill_dir" >&2; problems=1; continue
  fi
  seen[$skill]="$skill_dir"
  for d in "${HARNESS_SKILL_DIRS[@]}"; do want_link "$d/$skill" "../../$skill_dir"; done
done

# Remove links whose canonical skill no longer exists (links only).
for d in "${HARNESS_SKILL_DIRS[@]}"; do
  [[ -d "$d" ]] || continue
  for link in "$d"/*; do
    [[ -L "$link" ]] || continue
    if [[ ! -e "$link" ]]; then
      if (( CHECK )); then echo "BROKEN: $link"; problems=1; else rm "$link"; echo "removed broken link $link"; fi
    fi
  done
done

exit $problems
