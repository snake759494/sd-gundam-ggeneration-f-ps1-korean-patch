#!/bin/bash
# shots.sh "명령..." : 명령의 @N 은 orig/sN.png, 끝나면 orig/m.png 로 모음
cd "$(dirname "$0")/.."; rm -f orig/s?.png
timeout 110 python scripts/c.py "$(echo "$1" | sed 's#@\([0-9]\)#orig/s\1.png#g')" | grep -v '\.png$'
python scripts/mm.py orig/m.png $(ls orig/s?.png)
