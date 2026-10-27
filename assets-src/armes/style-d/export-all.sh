#!/bin/bash
# Re-exports the 8 style-D weapons: Blender (raw glb, palette texture, grip node) then gltf-transform
# (meshopt + WebP, --prune false keeps the empty `grip` node), written over public/assets/armes3d/.
# usage: bash assets-src/armes/style-d/export-all.sh [workdir]
cd "$(dirname "$0")/../../.."
WORK="${1:-${TEMP:-/tmp}/sd}"
BLENDER="/c/Program Files/Blender Foundation/Blender 5.0/blender.exe"
mkdir -p "$WORK/opt"
# name | script | game file name (names kept so src/ does not change)
while IFS='|' read -r name script out; do
  "$BLENDER" -b -P "assets-src/armes/$script" -- "$WORK" 2>&1 | grep -E "DONE|Error|Traceback|rror"
  npx --yes @gltf-transform/cli@4 optimize "$WORK/$name-raw.glb" "$WORK/opt/$out" \
    --compress meshopt --simplify false --palette false --instance false --join-named false \
    --flatten false --join false --prune false --texture-size 512 --texture-compress webp 2>&1 | grep "info:"
  cp "$WORK/opt/$out" "public/assets/armes3d/$out"
done <<'LIST'
duck|duck/duck_D.py|duck-anim-512.glb
pan|frying-pan/pan.py|frying-pan-v2-512.glb
banana|banana/banana_D.py|banana-512.glb
stapler|stapler/stapler_D.py|stapler-anim-512.glb
baguette|baguette/baguette_D.py|baguette-512.glb
chair|office-chair/chair_D.py|office-chair-512.glb
gnome|gnome/gnome_D.py|gnome-512.glb
phone|smartphone/phone_D.py|smartphone-512.glb
LIST
