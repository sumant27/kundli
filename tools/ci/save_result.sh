#!/bin/bash
# Puts a result folder into this branch, so it can be read without the Actions page:  tools/ci/save_result.sh <folder> "<message>"
set +e
git config user.name "github-actions[bot]"; git config user.email "41898282+github-actions[bot]@users.noreply.github.com"
git add -f "$1"; git commit -q -m "$2 [skip ci]" || exit 0
n=$(git stash list | wc -l); git stash -u -q || true   # files a build or a test left behind would stop the rebase
# -X theirs: when an older result was written meanwhile, the new one stays
for i in 1 2 3 4 5; do git pull -q --rebase -X theirs && git push -q && break; sleep $((i * 5)); done
[ "$(git stash list | wc -l)" -gt "$n" ] && git stash pop -q   # a later step still needs the built files
exit 0
