#!/bin/sh
# Prepare a local gh-pages commit from the production build. Does not push.
set -eu
root="$(CDPATH= cd -- "$(dirname -- "$0")/.." && pwd)"
cd "$root"
[ "$(git rev-parse --show-toplevel)" = "$root" ] || { echo "Wrong repository" >&2; exit 1; }
[ -z "$(git status --porcelain)" ] || { echo "Commit reviewed source changes first" >&2; exit 1; }
if [ -x "$root/.venv/bin/python" ]; then py="$root/.venv/bin/python"; else py=python3; fi
"$py" -m unittest discover -s tests -v
"$py" build.py
gitdir="$(git rev-parse --absolute-git-dir)"
temp="$(mktemp -d)"
trap 'rm -rf "$temp"' EXIT HUP INT TERM
export GIT_INDEX_FILE="$temp/index"
cd "$root/dist"
# Stage generated public paths only; never stage source, demos, or private work.
git --git-dir="$gitdir" --work-tree="$root/dist" read-tree --empty
git --git-dir="$gitdir" --work-tree="$root/dist" add -f -- .nojekyll index.html assets opinions
if [ -f CNAME ]; then git --git-dir="$gitdir" --work-tree="$root/dist" add -f -- CNAME; fi
tree="$(git --git-dir="$gitdir" write-tree)"
unset GIT_INDEX_FILE
cd "$root"
if previous="$(git rev-parse --verify refs/heads/gh-pages 2>/dev/null)"; then
  if [ "$tree" = "$(git rev-parse "$previous^{tree}")" ]; then
    echo "gh-pages already matches production output."
    exit 0
  fi
  next="$(git commit-tree "$tree" -p "$previous" -m "Build public website")"
  git update-ref refs/heads/gh-pages "$next" "$previous"
else
  next="$(git commit-tree "$tree" -m "Build public website")"
  git update-ref refs/heads/gh-pages "$next" 0000000000000000000000000000000000000000
fi
echo "Prepared local gh-pages at $(git rev-parse --short refs/heads/gh-pages). Nothing pushed."
