#!/bin/zsh
# One Blender at a time on this Mac: the shared lockf lock, then /tmp/blender.lock (a folder) that every project's runner takes.
# Full speed inside. From anywhere: blender/blender.sh -P blender/<script>.py -- key=value ...
B=/Applications/Blender.app/Contents/MacOS/Blender
mkdir -p "$HOME/Library/Caches/momo-threads" "$(dirname "$0")/build"
exec lockf -k "$HOME/Library/Caches/momo-threads/blender.lock" zsh -c '
  until mkdir /tmp/blender.lock 2>/dev/null; do
    if [ -f /tmp/blender.lock/pid ] && ! kill -0 "$(cat /tmp/blender.lock/pid)" 2>/dev/null; then rm -rf /tmp/blender.lock; continue; fi
    sleep 3
  done
  echo $$ > /tmp/blender.lock/pid; echo "CameraShelf $$" > /tmp/blender.lock/owner
  trap "rm -rf /tmp/blender.lock" EXIT INT TERM
  "$0" -b -t 0 --factory-startup --python-exit-code 1 "$@"
' "$B" "$@"
