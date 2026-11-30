#!/bin/zsh
# usage: mobileshot.sh page.html out.png  — Chrome's window cannot go below ~500 px, so the page is framed at 390 px
html=$1; out=$2
wrap=$(dirname $html)/.mobile-wrap.html
echo "<!doctype html><body style='margin:0;background:#0d0b09'><iframe src='$(basename $html)' style='border:0;width:390px;height:8990px;display:block'></iframe>" > $wrap
"/Applications/Google Chrome.app/Contents/MacOS/Google Chrome" --headless=new --disable-gpu --hide-scrollbars \
  --force-device-scale-factor=2 --window-size=390,9000 --virtual-time-budget=6000 --allow-file-access-from-files \
  --screenshot="$out" "file://$wrap" >/dev/null 2>&1
rm -f $wrap
uv run --with numpy --with pillow python - "$out" <<'PY'
import sys, numpy as np
from PIL import Image
p = sys.argv[1]; im = Image.open(p).convert("RGB").crop((0, 0, 780, 18000)); a = np.asarray(im).astype(int)
rows = np.where(np.abs(a - a[-1, 0]).sum(-1).max(1) > 12)[0]
im.crop((0, 0, 780, min(im.height, int(rows.max()) + 96))).save(p)
print(p, 780, int(rows.max()) + 96)
PY
