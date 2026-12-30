#!/usr/bin/env bash
# host.sh put NNN  -> push videos/bqNNN.mp4 to branch media (fresh orphan) and check the raw URL
# host.sh clear    -> force-push an empty orphan commit to media
set -e; cd /home/claude/brainquake-media; B=$(git rev-parse --abbrev-ref HEAD); git worktree prune; git branch -D -q tmp-media 2>/dev/null || true
T=$(mktemp -d); git worktree add -q --detach "$T"; cd "$T"; git checkout -q --orphan tmp-media; git rm -rqf --cached . >/dev/null; find . -mindepth 1 -maxdepth 1 ! -name .git -exec rm -rf {} +
MSG="Empty media branch"
if [ "$1" = put ]; then mkdir videos; F=$(python3 -c "import json;print([q['file'] for q in json.load(open('/home/claude/brainquake-media/engine/work/queue.json')) if q['n']=='$2'][0])"); cp "/home/claude/out/$F" videos/bq$2.mp4; git add videos; MSG="Host bq$2 for upload"; fi
git -c user.name="$(git -C /home/claude/brainquake-media config user.name)" commit -q --allow-empty -m "$MSG

Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>
Claude-Session: https://claude.ai/code/session_01NfWLzGxfV6YshgRAtrnYGV"
git push -q -f origin HEAD:media 2>&1 | grep -v -e negotiation -e acknowledgments || true
cd /home/claude/brainquake-media; git worktree remove --force "$T"; git branch -D -q tmp-media 2>/dev/null || true
sleep 4; U=https://raw.githubusercontent.com/jacobrossdinsmore/brainquake-media/media/videos/bq$2.mp4
[ "$1" = put ] && curl -sI "$U" | grep -iE "^HTTP/2|content-length" && echo "$U" || git ls-remote origin media
