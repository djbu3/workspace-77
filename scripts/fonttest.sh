#!/bin/bash
set -eu
cat > work/font.conf <<EOF
<?xml version="1.0"?>
<!DOCTYPE fontconfig SYSTEM "urn:fontconfig:fonts.dtd">
<fontconfig><include>/etc/fonts/fonts.conf</include><dir>$PWD/work/font</dir><cachedir>$PWD/work/fontcache</cachedir></fontconfig>
EOF
export FONTCONFIG_FILE="$PWD/work/font.conf"
export PYTHONPATH=scripts
fc-match 'Roboto Mono:style=Bold' > evidence/font.txt
sha256sum work/font/RobotoMono.ttf >> evidence/font.txt
python3 -c "import replay;replay.mode='withfont';print(replay.one('kkckrnz__treble__treble'))"
