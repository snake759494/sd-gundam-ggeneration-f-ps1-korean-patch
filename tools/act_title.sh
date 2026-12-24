#!/bin/bash
# 디스크4 액션 버전 타이틀 메뉴(PLAY GAME)까지
cd "$(dirname "$0")/.."
C=$(ls ../*"Disc 4"*"[KR].cue"); bash scripts/run.sh "$(cygpath -m "$(realpath "$C")")"; sleep 2
timeout 110 python scripts/c.py "w 14;p start;w 3;p start;w 4;p start;w 3;p o;w 2;p o;w 2;p o;w 2;p o;w 3;p left;w 3;p o;w 2;p o;w 2;w 10;p start;w 3" >/dev/null
