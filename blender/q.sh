#!/bin/zsh
# queue a batch in the background: blender/q.sh <logname> "step;step;..."  (steps as in batch.py). Packs every camera whose raw GLB is new.
cd "$(dirname "$0")/.."; L=blender/build/$1.log; : > $L
nohup zsh -c 'blender/blender.sh -P blender/batch.py -- "do='"$2"'" 2>&1 | grep --line-buffered -E "^(BUILT|LOOK|EXPORTED|baked|atlas|culled|parts|objects|  !|SHELF|LM|  size|  open)|!!|Error|error|GPU|Metal|emory|Traceback|^  File"; echo FINISHED' >> $L 2>&1 &
