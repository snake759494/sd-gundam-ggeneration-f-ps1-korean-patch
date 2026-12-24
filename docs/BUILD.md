# 직접 빌드하기

## 준비물
- 원본 bin/cue(README의 해시와 일치)를 한 폴더에 두고, 그 아래 `work/` 에서 작업합니다. `tools/` 는 `work/scripts/` 로, `text/ko/` 는 `work/tr/out/` 으로 옮깁니다(`ui/` 는 `work/tr/ui/`, `disc4/` 는 `work/tr/act/`).
- Python 3.13, `pip install pillow numpy opencv-python`, xdelta3, 글꼴(`FONT_CREDITS.md`)

## 순서
1. `ext.py`, `extract.py` — 원본 파일과 원문을 추출
2. `kmovie.py`, `kmovie.py -4` — 자막 프레임 생성
3. `build.py 1 2 3`, `build4.py` — 한글판 Track 1과 cue를 기록
4. `chk.py`, `audit.py 8 122` — 검사
5. `xdelta3 -e -0 -S none -A -f -s 원본.bin 결과.bin 패치.xdelta`

일본어 원문과 원문에서 만든 이름 대조표는 저장소에 없습니다. 직접 추출한 자료로 만들어야 하므로 이 저장소만으로는 바로 빌드되지 않습니다. 도구는 제작 과정에서 쓴 그대로라 다른 환경에서는 손질이 필요합니다.

## 번역문 형식
`번호<탭>문장`. `|` 는 줄바꿈, `~` 는 말줄임표입니다. `st*` 는 스테이지 대사, `se*` 는 전투 대사, `pr*` 는 도감, `nt*` 는 시리즈 해설입니다.
