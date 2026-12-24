#!/bin/bash
# boot.sh [디스크]: KR 이미지로 부팅해 타이틀 메뉴까지
cd "$(dirname "$0")/.."
bash scripts/run.sh "D:/ps1/SD건담G제네레이션F_일반판/SD Gundam - GGeneration-F (Japan) (Disc ${1:-1}) [KR].cue"
python scripts/title.py
