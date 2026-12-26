#!/usr/bin/env bash
set -euo pipefail
source personal/upstream.env
hook=app/src/main/java/com/shatyuka/zhiliao/hooks/FeedTopHotBanner.java
test "$(git -C upstream rev-parse HEAD)" = "$UPSTREAM"
test "$(git -C upstream rev-parse HEAD:"$hook")" = "$ORIGINAL" || {
  echo "::error::Upstream changed the top-hot filter. Review it before replacing."
  exit 1
}
git -C upstream diff --exit-code HEAD --
patch=patches/zhiliao/FeedTopHotBanner.java
if grep -Ei 'deserialize|setResult\(|autojackson' "$patch"; then
  echo "::error::Review login safety before changing the filter strategy."
  exit 1
fi
grep -Fq '"postRefreshSucceed"' "$patch"
grep -Fq '"switch_feedtophot"' "$patch"
grep -Fq '"switch_mainswitch"' "$patch"
install -m644 "$patch" "upstream/$hook"
test "$(git -C upstream diff --name-only HEAD)" = "$hook"
install -Dm644 personal/PersonalFeedTest.java upstream/app/src/test/java/com/shatyuka/zhiliao/hooks/PersonalFeedTest.java
