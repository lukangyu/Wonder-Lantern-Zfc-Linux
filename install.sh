#!/bin/sh
set -eu
cd "$(dirname "$0")"
/usr/bin/python3 prepare.py "$@"
dir=$(pwd)
mkdir -p "$HOME/.local/share/applications"
entry="$HOME/.local/share/applications/wonder-zfc.desktop"
cat > "$entry" <<EOF
[Desktop Entry]
Type=Application
Name=Wonder Lantern Z fc
Name[zh_CN]=Wonder Lantern Z fc 神灯工具
Comment=Offline LUT and shutter sound editor for Nikon Z fc
Exec=/usr/bin/python3 "$dir/app.py"
Icon=$dir/wonder-zfc.svg
Categories=Graphics;Photography;
Keywords=ZFC;Nikon;LUT;神灯;快门;
Terminal=false
EOF
chmod +x "$entry"
echo "Installed. Search for Wonder Lantern Z fc in your application menu."
