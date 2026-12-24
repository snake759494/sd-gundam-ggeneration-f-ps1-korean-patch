#!/bin/bash
# run.sh <cue> : 내가 띄운 에뮬레이터만 다시 시작
cd "$(dirname "$0")/.."
taskkill //F //IM ggf_emu.exe >/dev/null 2>&1
powershell -NoProfile -c "Get-CimInstance Win32_Process -Filter \"Name='python.exe'\" | ? { \$_.CommandLine -like '*scripts/srv.py D:/ps1/SD*_*/work/all.m3u*' -or \$_.CommandLine -like '*scripts/srv.py*GGeneration-F*' } | % { Stop-Process -Id \$_.ProcessId -Force }"
(nohup python scripts/srv.py "$1" > srv.log 2>&1 &)
sleep 6
