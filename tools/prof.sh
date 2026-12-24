#!/bin/bash
# 도감까지 들어가 화면 찍기: prof.sh "명령"
cd "$(dirname "$0")/.."; bash scripts/boot.sh ${2:-1} | tail -1
bash scripts/shots.sh "p up;w 1;p o;w 5;p o;w 6;p o;w 6;p o;w 6;$1"
