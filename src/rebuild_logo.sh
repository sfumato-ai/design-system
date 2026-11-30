#!/bin/zsh
# Rebuilds every file that carries the mark: SVG masters, copies, PNG exports, context sheet, motion.
set -e
C=/Users/zuppif/Documents/local-artifacts/sfumato-c
cd $C/src
uv run --with numpy --with fonttools python logo_build.py >/dev/null
cp $C/logo/final/*.svg $C/assets/; cp $C/logo/final/*.svg $C/apps/
cp $C/logo/final/sfumato-lockup*.svg $C/logo/final/sfumato-mark*.svg $C/logo/final/favicon.svg $C/site/
uv run --with resvg-py --with numpy --with fonttools python export_assets.py
./shot.sh $C/logo/context.html $C/logo/context-v1@2x.png 1600 900 2 >/dev/null
uv run --with numpy --with pillow python motion.py >/dev/null
cd $C/apps && ../src/shot.sh $PWD/og.html $PWD/og-1200x630.png 1200 630 >/dev/null && ../src/shot.sh $PWD/ig.html $PWD/ig-profile.png 1200 960 >/dev/null && ../src/shot.sh $PWD/card.html $PWD/business-card.png 1400 820 >/dev/null && cp og-1200x630.png x-header-1500x500.png ../assets/
cd $C/site && ../src/fullshot.sh $PWD/index.html $PWD/shots/landing-1440.png 1440 >/dev/null && ../src/mobileshot.sh $PWD/index.html $PWD/shots/landing-390.png >/dev/null
../src/shot.sh $PWD/workspace.html $PWD/shots/workspace-1440@2x.png 1440 900 2 >/dev/null && ../src/shot.sh $PWD/workspace.html $PWD/shots/workspace-1440.png 1440 900 >/dev/null && ../src/mobileshot.sh $PWD/workspace.html $PWD/shots/workspace-390.png >/dev/null
uv run --with pillow python -c "
from PIL import Image
Image.open('shots/landing-1440.png').crop((0,0,1440,900)).save('shots/landing-hero-1440.png')
Image.open('shots/landing-390.png').crop((0,0,780,1688)).save('shots/landing-hero-390.png')"
echo rebuilt
