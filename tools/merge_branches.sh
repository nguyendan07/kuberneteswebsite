#!/usr/bin/env bash
# Merge fork branches onto the current branch of an upstream clone, skipping any that fail.
#
# Usage (run inside the clone, on the branch to build): merge_branches.sh FORK_URL "branch1 branch2"
#
# A branch is skipped (never fails the build) when its name is invalid, it does not exist on
# the fork, or it conflicts with upstream. Skips are reported as workflow warnings and in the
# job summary, so a conflict shows up as a message instead of a broken branch.
set -uo pipefail

fork_url=${1:?fork url}
branches=${2:-}

git config user.name "github-actions[bot]"
git config user.email "41898282+github-actions[bot]@users.noreply.github.com"
git remote add fork "$fork_url" 2>/dev/null || git remote set-url fork "$fork_url"

merged=()
skipped=()
for b in $branches; do
  if ! [[ $b =~ ^[A-Za-z0-9._/-]+$ ]]; then
    skipped+=("$b (invalid branch name)")
    continue
  fi
  if ! git fetch --no-tags --quiet fork "refs/heads/$b" 2>/dev/null; then
    skipped+=("$b (not found on the fork)")
    continue
  fi
  if git merge --no-edit --no-ff -m "Merge fork branch $b" FETCH_HEAD >/dev/null 2>&1; then
    merged+=("$b")
  else
    git merge --abort 2>/dev/null
    skipped+=("$b (merge conflict with upstream)")
  fi
done

{
  echo "### Fork branches merged onto upstream"
  echo "- merged: ${merged[*]:-none}"
  if [ ${#skipped[@]} -gt 0 ]; then
    printf -- '- skipped: %s\n' "${skipped[@]}"
  fi
} | tee -a "${GITHUB_STEP_SUMMARY:-/dev/null}"

for s in "${skipped[@]:-}"; do
  [ -n "$s" ] && echo "::warning title=Branch skipped::$s"
done
exit 0
