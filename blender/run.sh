#!/bin/zsh
# several scripts in ONE Blender (one wait for the shared lock): blender/run.sh "digital.py look.py" id=digital views=back,q
cd "$(dirname "$0")/.."; a=(); for s in ${=1}; do a+=(-P blender/$s); done; shift
blender/blender.sh $a -- "$@" 2>&1 | grep --line-buffered -E '^(BUILT|LOOK|EXPORTED|baked|atlas|culled|parts|SHELF|LM|  size|  open)|!!|Error|Traceback|^  File'
