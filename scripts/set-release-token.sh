#!/usr/bin/env bash
# Create or renew the token Release Please uses, and save it as the RELEASE_PLEASE_TOKEN secret.
#
# usage: scripts/set-release-token.sh [DAYS]    (default 90, at most 366)
#
# GitHub creates fine-grained tokens only in the browser. This script opens the token page with
# the name, expiry and permissions filled in. GitHub's link cannot pre-select repositories, so you
# choose "Only select repositories", pick this repository, click Generate and paste the token here.
# The script saves the token only when it reaches this repository and no other one you own or
# collaborate on, then prints its expiry date; the next release run confirms its write access.
# The token is never shown or written to disk. Needs: gh (signed in), curl, jq.
set -euo pipefail

days=${1:-90}
[[ $days =~ ^[0-9]+$ ]] && (( days >= 1 && days <= 366 )) || { echo "DAYS must be 1 to 366" >&2; exit 2; }
# The repository this clone pushes to (origin), so a fork gets its own token.
origin=$(git remote get-url origin)
repo=$(sed -E 's#^(https://[^/]+/|[^@]+@[^:]+:|ssh://[^/]+/)##; s#\.git$##; s#/$##' <<<"$origin")
[[ $repo =~ ^[A-Za-z0-9-]+/[A-Za-z0-9._-]+$ ]] || { echo "cannot read owner/name from origin: $origin" >&2; exit 2; }
owner=${repo%/*}
name="release-please ${repo#*/}"; name=${name:0:40}
url="https://github.com/settings/personal-access-tokens/new?name=$(jq -rn --arg s "$name" '$s|@uri')"
url+="&description=$(jq -rn --arg s "Release Please for $repo (contents, pull requests, issues)" '$s|@uri')"
url+="&target_name=$owner&expires_in=$days&contents=write&pull_requests=write&issues=write"

echo "1. Opening the token page. Under Repository access, choose 'Only select repositories'"
echo "   and pick $repo only (the page cannot pre-select it)."
echo "   (If it does not open: $url)"
if command -v wslview >/dev/null; then wslview "$url"
elif command -v powershell.exe >/dev/null; then powershell.exe -NoProfile -Command "Start-Process '$url'" >/dev/null
elif command -v open >/dev/null; then open "$url"
elif command -v xdg-open >/dev/null; then xdg-open "$url" >/dev/null 2>&1
fi
echo "2. Click Generate token, copy it, and paste it here (input is hidden):"
read -rs token; echo
[[ -n $token ]] || { echo "no token given" >&2; exit 1; }

api() { printf 'Authorization: Bearer %s\n' "$token" | curl -sS -H @- "$@"; }
headers=$(api -o /dev/null -D - "https://api.github.com/repos/$repo")
status=$(awk 'NR==1{print $2}' <<<"$headers")
[[ $status == 200 ]] || { echo "GitHub refused the token (HTTP $status)" >&2; exit 1; }
expiry=$(awk -F': ' 'tolower($1)=="github-authentication-token-expiration"{print $2}' <<<"$headers" | tr -d '\r')

# Repository access: exactly this repository (fail closed on anything else).
reached=$(api "https://api.github.com/user/repos?per_page=100" | jq -r '.[].full_name' | sort)
others=$(grep -vxF "$repo" <<<"$reached" | grep -c . || true)
if (( others > 0 )) || ! grep -qxF "$repo" <<<"$reached"; then
  echo "Not saved: the token must reach $repo and nothing else (it reaches $others other repositories)." >&2
  echo "Delete it at https://github.com/settings/personal-access-tokens and run this script again," >&2
  echo "choosing 'Only select repositories' with $repo only." >&2
  exit 1
fi

printf %s "$token" | gh secret set RELEASE_PLEASE_TOKEN -R "$repo"
echo "Saved RELEASE_PLEASE_TOKEN for $repo. Expires: ${expiry:-unknown}. Run this script again before then."
