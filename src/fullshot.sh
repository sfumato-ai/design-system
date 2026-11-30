#!/bin/zsh
# usage: fullshot.sh page.html out.png width [scale]  — captures a tall window, then trims the empty tail
html=$1; out=$2; w=$3; s=${4:-1}
"/Applications/Google Chrome.app/Contents/MacOS/Google Chrome" --headless=new --disable-gpu --hide-scrollbars \
  --force-device-scale-factor=$s --window-size=$w,9000 --virtual-time-budget=6000 --allow-file-access-from-files \
  --screenshot="$out" "file://$html" >/dev/null 2>&1
uv run --with numpy --with pillow python - "$out" <<'PY'
import sys, numpy as np
from PIL import Image
p = sys.argv[1]; im = Image.open(p).convert("RGB"); a = np.asarray(im).astype(int)
rows = np.where(np.abs(a - a[-1, 0]).sum(-1).max(1) > 12)[0]
im.crop((0, 0, im.width, int(rows.max()) + 48)).save(p)
print(p, im.width, int(rows.max()) + 48)
PY
