#!/usr/bin/env bash
set -euo pipefail
cd /usr/local/google/home/linyuwei/.gemini/jetski/scratch/exsystem-podcast
exec 9>/tmp/exsystem-podcast.lock
flock -n 9 || { echo "Already running"; exit 0; }

while true; do
  before=$(ls -1 docs/audio/*.mp3 2>/dev/null | wc -l)
  MAX_NEW=10 python3 -u tools/batch.py
  python3 tools/build_feed.py
  after=$(ls -1 docs/audio/*.mp3 2>/dev/null | wc -l)
  if [ -n "$(git status --porcelain)" ]; then
    git add -A
    git commit -m "audio batch: ${after} episodes"
    git push
  fi
  if [ "$after" -eq "$before" ]; then
    echo "Caught up at ${after} episodes!"
    break
  fi
done
