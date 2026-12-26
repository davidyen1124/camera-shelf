#!/bin/zsh
# build + bake + pack + look at the packed GLB: blender/make.sh id [look args]   (one wait for the lock for build and bake)
cd "$(dirname "$0")/.."; id=$1; shift
blender/run.sh "$id.py bake.py" id=$id && node blender/pack.mjs $id && blender/run.sh look.py id=$id src=glb "$@"
echo DONE
