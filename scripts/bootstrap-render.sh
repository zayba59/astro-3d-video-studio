#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT"
for tool in git python3 node ffmpeg ffprobe blender; do
  command -v "$tool" >/dev/null || { echo "Missing dependency: $tool" >&2; exit 1; }
done
node -e 'if (+process.versions.node.split(".")[0] < 22) process.exit(1)'
mkdir -p .render-tools
if [ ! -d .render-tools/cinecode/.git ]; then
  git clone https://github.com/sarpstar/cinecode.git .render-tools/cinecode
fi
git -C .render-tools/cinecode rev-parse HEAD
python3 -m unittest discover -s .render-tools/cinecode/tests
blender --background --factory-startup --python-expr 'import bpy; print(bpy.app.version_string)'
ffmpeg -version
