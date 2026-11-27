# 재빌드

## 준비물

- Python 3.11 이상, `pip install pillow lzallright keystone-engine capstone`
- Git for Windows의 bash
- Dolphin의 `DolphinTool.exe`
- 원본 북미판 GGEE41 디스크(RVZ 또는 ISO). ISO로 바꿨을 때 MD5가 README 표의 값이어야 합니다.
- 글꼴(`docs/FONT_CREDITS.md`): 나눔스퀘어네오는 저장소 최상위, 갈무리11은 `tools/fonts/`에 둡니다.
- (배포 파일을 만들 때) xdelta3

## 순서

```bash
DolphinTool.exe extract -i 'Beyond Good & Evil (USA) (En,Es).rvz' -o work/ext
mkdir -p work/tr && cp text/ko_*.json work/tr/
cd tools/py
python extract.py      # work/en_unique.json : 영어 원문 목록(번역 번호의 기준)
python verify_tr.py    # 제어 코드 검사
python prep_tex.py     # work/tgt : 다시 그릴 텍스처 원본과 팔레트
python texpatch.py     # work/texpatch : 한글로 다시 그린 텍스처
python build.py ../../work/patched.iso   # 문장·글꼴·그림 교체, main.dol 수정, ISO 작성
```

## 배포 파일 만들기

```bash
xdelta3 -e -0 -S none -s original.iso work/patched.iso BeyondGoodAndEvil_KR_v1.3.xdelta
```

결과 ISO의 MD5가 README 표의 값(`2e4e91d1b5f1e7b20e1c1269adac9e23`)과 같으면 배포판과 같은 결과입니다.

## 확인용 도구

`tools/emu.py`, `tools/dsu.py`는 Dolphin을 띄우고 가상 패드(DSU)로 조작하며 화면을 캡처합니다. `tools/play.py`, `tools/bot.py`는 자동 진행, `tools/grid.py`는 캡처 모음, `tools/sstate.py`는 상태 저장 파일에서 메모리를 꺼냅니다. Dolphin은 `tools/Dolphin/`에 둡니다.
