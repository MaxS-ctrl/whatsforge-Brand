#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
APP=WhatsforgeMinecraftLauncher
rm -rf build dist AppDir
python3 -m pip install --user --upgrade pyinstaller "minecraft-launcher-lib>=8.0,<9"
python3 -m PyInstaller --noconfirm --clean --onefile --name "$APP" minecraft_launcher.py
mkdir -p AppDir/usr/bin AppDir/usr/share/icons/hicolor/256x256/apps
cp "dist/$APP" "AppDir/usr/bin/$APP"
cat > AppDir/AppRun <<'EOF'
#!/bin/sh
HERE="$(dirname "$(readlink -f "$0")")"
exec "$HERE/usr/bin/WhatsforgeMinecraftLauncher" "$@"
EOF
chmod +x AppDir/AppRun
cat > AppDir/whatsforge-minecraft.desktop <<'EOF'
[Desktop Entry]
Name=Whatsforge Minecraft Launcher
Comment=Launch Minecraft Java Edition and its official demo
Exec=WhatsforgeMinecraftLauncher
Icon=whatsforge-minecraft
Type=Application
Categories=Game;
Terminal=false
EOF
cat > AppDir/usr/share/icons/hicolor/256x256/apps/whatsforge-minecraft.svg <<'EOF'
<svg xmlns="http://www.w3.org/2000/svg" width="256" height="256" viewBox="0 0 256 256"><rect width="256" height="256" rx="48" fill="#101725"/><path d="M42 66h172v124H42z" fill="#8b7cff"/><path d="M64 88h128v80H64z" fill="#222b43"/><path d="M88 110h28v28H88zm52 0h28v28h-28zM114 142h28v18h-28z" fill="#dcd7ff"/></svg>
EOF
cp AppDir/usr/share/icons/hicolor/256x256/apps/whatsforge-minecraft.svg AppDir/whatsforge-minecraft.svg
chmod +x AppDir/AppRun
if [ ! -x ./appimagetool-x86_64.AppImage ]; then
  curl -L --fail --retry 3 -o appimagetool-x86_64.AppImage https://github.com/AppImage/AppImageKit/releases/download/continuous/appimagetool-x86_64.AppImage
  chmod +x appimagetool-x86_64.AppImage
fi
ARCH=x86_64 ./appimagetool-x86_64.AppImage AppDir "Whatsforge-Minecraft-Launcher-x86_64.AppImage"
