#!/usr/bin/env bash
# Instalación en el servidor Linux de Claude Code en la nube (el contenedor se borra entre sesiones: correr al empezar si falta ~/.venvs/documental-animado).
set -euo pipefail
AQUI="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
S="$HOME/.claude/skills/documental-animado"; V="$HOME/.venvs/documental-animado/bin/python"
mkdir -p "$S" && cp -r "$AQUI/." "$S/"
egl_https() {   # plan B (29-nov): los mirrors de Ubuntu por HTTP dan 503/504 en la nube → bajar los .deb por HTTPS e instalarlos con dpkg
  local T; T=$(mktemp -d); . /etc/os-release
  for d in "$VERSION_CODENAME-updates" "$VERSION_CODENAME"; do
    curl -fsS --retry 3 --max-time 120 "https://archive.ubuntu.com/ubuntu/dists/$d/main/binary-amd64/Packages.gz" | gunzip > "$T/P-$d"; done
  for p in libegl1 libegl-mesa0; do
    f=$(awk -v p="$p" '$1=="Package:"{x=($2==p)} x&&/^Filename:/{print $2; exit}' "$T/P-$VERSION_CODENAME-updates" "$T/P-$VERSION_CODENAME" | head -1)
    curl -fsS --retry 3 -o "$T/$p.deb" "https://archive.ubuntu.com/ubuntu/$f"; done
  dpkg -i "$T"/*.deb >/dev/null; rm -rf "$T"; }
if ! ldconfig -p | grep -q 'libEGL.so.1'; then
  timeout 300 apt-get install -y -q libegl1 libegl-mesa0 libgl1 >/dev/null 2>&1 \
  || (timeout 300 apt-get update -q >/dev/null 2>&1 && timeout 300 apt-get install -y -q libegl1 libegl-mesa0 libgl1 >/dev/null 2>&1) \
  || egl_https
fi
[ -x "$V" ] || uv venv --seed --python 3.12 "$HOME/.venvs/documental-animado" -q
uv pip install --python "$V" -q -r "$S/requirements.txt" "playwright==1.63.0"   # 1.63 = el Chromium ya instalado en /opt/pw-browsers (no correr playwright install)
"$V" -c "import skia,cv2,faster_whisper" && echo "LISTO · PY=$V"
