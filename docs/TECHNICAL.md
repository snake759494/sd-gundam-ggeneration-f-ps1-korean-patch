# 기술 설명

- **디스크:** 트랙 1은 MODE2/2352. 디스크 1~3은 실행 파일(SLPS_029.xx), `OVL.BIN`(오버레이 122개), `DATA.BIN`이 같은 내용이고 영상만 다르다. 바뀐 섹터만 고치고 EDC/ECC를 다시 계산한다(`tools/build.py`, `tools/cdsec.py`, `tools/iso.py`).
- **대사:** 스테이지 오버레이(8~121) 안의 문자열. 길이가 달라지면 오버레이 안의 빈자리로 옮기고 코드의 참조를 고친다(`tools/bstage.py`).
- **글꼴:** 실행 파일을 후킹해 한글 글리프와 반 칸 공백을 처리한다. 파일 이름표를 24비트 해시로 줄여 글리프 자리를 만들었다(`tools/engine.py`, `tools/masm.py`).
- **메뉴·도감:** 별도 글자표를 쓰는 12×12, 11×11 글꼴(`tools/mfont.py`, `tools/ctab.py`). 공용 오버레이의 화면 문자열은 `tools/bui.py`, 자료 파일은 `tools/bdata.py`.
- **그림 글자:** TIM에서 원본 글자 영역의 위치와 크기를 재서 같은 자리에 다시 그린다(`tools/bimg.py`, `tools/gt.py`).
- **동영상:** 자막이 나오는 장면의 MDEC 프레임만 다시 부호화해 원래 섹터 수에 맞춘다. 음성은 그대로다(`tools/kmovie.py`, `tools/mcodec.py`).
- **디스크 4:** 메뉴와 액션 버전은 구조가 달라 따로 처리한다(`tools/build4.py`, `tools/act4.py`, `tools/pak4.py`).
- **검사:** 줄 수·폭·제어 코드(`tools/chk.py`), 빌드된 오버레이를 참조로 되읽는 전수 검사(`tools/audit.py`).
- **게임 안 확인:** DuckStation을 화면 뒤에서 띄우고 GDB 연결과 창 메시지로 조작한다(`tools/srv.py`, `tools/emu.py`, `tools/tour3.py`).
