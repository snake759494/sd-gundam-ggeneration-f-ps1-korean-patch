#!/bin/bash
# warp.sh 시리즈번호(0=A) 스테이지(1~) [디스크] : 새 게임에서 원하는 무대로 (값 고정, 빠른 진행 켜 둠)
cd "$(dirname "$0")/.."; bash scripts/run.sh "D:/ps1/SD건담G제네레이션F_일반판/work/all.m3u" >/dev/null; python scripts/c.py "k turbo"; python scripts/title.py
S=$(printf %02x $1)00; T=$(printf %02x $2)00
python scripts/c.py "p o;w 1;p o;w 2;p o;w 2;p o;w 3;fz 800aaf38 $S;fz 800aaeea $T;p o;w 4"
