#!/bin/bash
# 디스크4 액션 버전 새 게임 1장까지(배경 실행용)
cd "$(dirname "$0")/.."
C=$(ls ../*"Disc 4"*"[KR].cue"); bash scripts/run.sh "$(cygpath -m "$(realpath "$C")")"
timeout 110 python scripts/c.py "w 14;p start;w 3;p start;w 4;p start;w 3;p o;w 2;p o;w 2;p o;w 2;p o;w 3;p left;w 3;p o;w 2;p o;w 2;p o;w 2;p o;w 2;p o;w 10" >/dev/null
timeout 110 python scripts/c.py "p start;w 5;p o;w 4;p o;w 4;p o;w 6;p o;w 4;p start;w 3;p start;w 6;p start;w 6" >/dev/null
