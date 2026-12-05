#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
APPDIR="$ROOT/ButtonClicker.AppDir"
OUT="$ROOT/ButtonClicker-x86_64.AppImage"
TOOLS="$ROOT/.tools"
mkdir -p "$TOOLS" "$APPDIR/usr/bin" "$APPDIR/usr/share/applications" "$APPDIR/usr/share/icons/hicolor/256x256/apps"

if ! command -v python3 >/dev/null 2>&1; then
  echo "Python 3 is required to build and run this AppImage." >&2
  exit 1
fi
if ! python3 -c 'import tkinter' >/dev/null 2>&1; then
  echo "Tkinter is missing. Install python3-tk, then run this script again." >&2
  exit 1
fi

cat > "$APPDIR/AppRun" <<'EOF'
#!/usr/bin/env bash
HERE="$(dirname "$(readlink -f "$0")")"
exec python3 "$HERE/usr/bin/clicker.py" "$@"
EOF
chmod +x "$APPDIR/AppRun"
install -m 755 "$ROOT/clicker.py" "$APPDIR/usr/bin/clicker.py"

cat > "$APPDIR/usr/share/applications/buttonclicker.desktop" <<'EOF'
[Desktop Entry]
Name=Button Clicker
Comment=Fullscreen one-button click game
Exec=AppRun
Icon=buttonclicker
Type=Application
Categories=Game;
Terminal=false
EOF
cp "$APPDIR/usr/share/applications/buttonclicker.desktop" "$APPDIR/buttonclicker.desktop"

cat > "$APPDIR/usr/share/icons/hicolor/256x256/apps/buttonclicker.svg" <<'EOF'
<svg xmlns="http://www.w3.org/2000/svg" width="256" height="256" viewBox="0 0 256 256">
<rect width="256" height="256" rx="48" fill="#10131c"/>
<rect x="30" y="70" width="196" height="116" rx="24" fill="#5865f2"/>
<text x="128" y="142" text-anchor="middle" font-family="sans-serif" font-size="38" font-weight="bold" fill="white">CLICK</text>
</svg>
EOF
cp "$APPDIR/usr/share/icons/hicolor/256x256/apps/buttonclicker.svg" "$APPDIR/buttonclicker.svg"

ARCH=x86_64
TOOL="$TOOLS/appimagetool-$ARCH.AppImage"
if [[ ! -x "$TOOL" ]]; then
  curl -L --fail --retry 3 \
    "https://github.com/AppImage/AppImageKit/releases/download/continuous/appimagetool-$ARCH.AppImage" \
    -o "$TOOL"
  chmod +x "$TOOL"
fi
ARCH="$ARCH" "$TOOL" "$APPDIR" "$OUT"
echo "Built: $OUT"
