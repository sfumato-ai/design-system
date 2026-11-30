#!/bin/zsh
# usage: shot.sh page.html out.png width height [scale]
html=$1; out=$2; w=$3; h=$4; s=${5:-1}
"/Applications/Google Chrome.app/Contents/MacOS/Google Chrome" --headless=new --disable-gpu --hide-scrollbars \
  --force-device-scale-factor=$s --window-size=$w,$h --virtual-time-budget=4000 --allow-file-access-from-files \
  --screenshot="$out" "file://$html" >/dev/null 2>&1
echo "$out $(sips -g pixelWidth -g pixelHeight "$out" | tail -2 | awk '{print $2}' | tr '\n' 'x')"
