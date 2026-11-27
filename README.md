# 비욘드 굿 앤 이블 GameCube 한글패치

GameCube 북미판 **비욘드 굿 앤 이블(Beyond Good & Evil, GGEE41)**용 비공식 한국어 패치입니다. 영어로 나오던 게임 안 문장과 영문 그림 글자를 한국어로 바꿨습니다.

- **대사·문장:** 대사, 힌트, 메뉴, 동물 도감, 메일, 상점·시스템 메시지, 크레딧 직함 등 게임 텍스트 3,724항목 전체를 직접 번역했습니다.
- **글꼴:** 게임 글꼴 4종에 한글을 새로 넣었습니다. 대사·메뉴·제목은 나눔스퀘어네오, HUD처럼 아주 작은 글씨는 갈무리11을 씁니다.
- **엔진 수정(main.dol):** 2바이트 한글 코드 처리, 글리프 UV 테이블 확장, 글꼴 텍스처 최대 크기 512 → 1024 확장
- **그림 글자:** 인트로 HTV 뉴스 자막, 조작법 라벨, 레이스 HUD 순위 표시를 원본 단어 위치·크기에 맞춰 한글로 다시 그렸습니다.

현재 배포판은 **v1.3 (2026-11-27)**입니다.

[패치 다운로드](https://github.com/snake759494/beyond-good-and-evil-gc-korean-patch/releases/latest) · [기술 설명](docs/TECHNICAL.md) · [재빌드](docs/BUILD.md) · [변경 기록](CHANGELOG.md) · [권리 안내](RIGHTS.md)

![타이틀](docs/images/01_title.png)

릴리즈에 첨부한 파일은 한글패치 **BeyondGoodAndEvil_KR_v1.3.xdelta** 하나입니다.

저장소에는 제작 소스와 한국어 번역만 공개합니다. 다음 파일은 넣지 않았습니다.
- 원본 디스크 이미지와 패치를 적용한 디스크 이미지
- 게임에서 추출한 파일
- 영어 원문
- 글꼴 파일과 외부 실행 파일

GitHub가 자동으로 만드는 Source code ZIP/TAR는 저장소 소스를 압축한 것이며, 게임 파일이 아닙니다.

## 게임 소개 및 대상 버전

『비욘드 굿 앤 이블』은 유비소프트 몽펠리에가 개발하고 유비소프트가 2003년 11월 북미에서 발매한 액션 어드벤처 게임입니다. 『레이맨』을 만든 미셸 앙셀이 감독했습니다. 외계 종족 돔Z의 공격에 시달리는 행성 힐리스에서, 사진기자 제이드가 삼촌 페이즈와 함께 정부군 알파 부대의 음모를 카메라로 파헤칩니다. 다이조 봉을 쓰는 전투, 잠입, 호버크래프트 탐험, 동물 사진 도감 채우기가 어우러집니다.

이 패치는 **북미판 GGEE41**에만 적용됩니다. 파일 이름보다 아래 표의 크기와 해시가 맞는지가 중요합니다.

## 적용할 원본

| 항목 | 값 |
| --- | --- |
| 게임 ID | GGEE41 |
| 원본 형식 | 수정되지 않은 북미판 GameCube 디스크 ISO (1,459,978,240 바이트) |
| **원본 ISO MD5** | `2142ae6ee5f2ab49583b193d521aec07` |
| 원본 ISO SHA-1 | `e66bb146ceac59d4b3f4281b2dc9501ffef92d7d` |
| 원본 ISO SHA-256 | `05ffa92fefb31ac6c8d446435df2f9e2d548254b6e769f1f20f859809fb77822` |
| (참고) RVZ로 받은 경우 RVZ MD5 | `c46ae17da25d24f6114564ba19b10b01` |
| xdelta 파일 크기 | 87,687,795 바이트 |
| xdelta SHA-256 | `eef869867b4ef42fb54249fd5795751d639ffe9e681d60dad0724bf0c728d76d` |
| 적용 결과 ISO 크기 | 1,459,978,240 바이트 |
| 적용 결과 ISO MD5 | `2e4e91d1b5f1e7b20e1c1269adac9e23` |
| 적용 결과 ISO SHA-1 | `080f62cfe9b24c01e35f605604520ca3fc200115` |
| 적용 결과 ISO SHA-256 | `5eae4c0a2ce8042c0f370ef37b355eaf43e1f827574f8e758c7bee6445781c2c` |

원본 게임 파일은 사용자가 직접 준비해야 합니다.

## 패치 적용 방법

### 1. RVZ·GCZ·CISO를 ISO로 바꾸기

xdelta는 **압축하지 않은 ISO**에만 적용됩니다. 원본이 RVZ 등 압축 형식이면 먼저 Dolphin에서 ISO로 바꿉니다.

1. Dolphin 게임 목록에서 게임을 우클릭하고 **파일 변환**을 고릅니다.
2. 형식을 **ISO**로 정하고 변환합니다. 이때 "쓰레기 데이터 제거"는 끄세요. 켜면 해시가 달라집니다.

명령줄에서는 다음과 같이 합니다.

```powershell
.\DolphinTool.exe convert -i '.\Beyond Good & Evil (USA) (En,Es).rvz' -o '.\Beyond Good & Evil (USA) (En,Es).iso' -f iso
```

### 2. 해시 확인

```powershell
Get-FileHash -Algorithm MD5 -LiteralPath '.\Beyond Good & Evil (USA) (En,Es).iso'
```

위 표와 다르면 적용을 중단하세요.

### 3. xdelta UI로 적용

1. 릴리즈에서 `BeyondGoodAndEvil_KR_v1.3.xdelta`를 받습니다.
2. xdelta3 패치를 지원하는 도구에서 **Apply Patch** 기능을 엽니다.
3. **Patch**에는 xdelta 파일을, **Source File**에는 해시가 일치하는 원본 `.iso`를 선택합니다.
4. **Output File**에는 새 파일 이름을 지정합니다(예: `Beyond Good & Evil (USA) (Korean).iso`).

xdelta는 호환성을 위해 압축 없이 만들었습니다. xdelta 자체는 [공식 프로젝트](https://github.com/jmacd/xdelta)를 참고하세요.

### 명령줄로 적용

```powershell
.\xdelta3.exe -d -s '.\Beyond Good & Evil (USA) (En,Es).iso' '.\BeyondGoodAndEvil_KR_v1.3.xdelta' '.\Beyond Good & Evil (USA) (Korean).iso'
```

### 4. 게임 실행

처음 나오는 언어 선택 화면에서 **ENGLISH**를 고르면 한국어로 진행됩니다. **ESPAÑOL**을 고르면 원래 스페인어로 나옵니다.

## 스크린샷

| | |
| --- | --- |
| ![타이틀 메뉴](docs/images/01_title.png) | ![HTV 뉴스 자막](docs/images/02_news.png) |
| ![인트로](docs/images/03_intro.png) | ![HUD](docs/images/04_hud.png) |
| ![전투](docs/images/05_battle.png) | ![메뉴](docs/images/06_menu.png) |

## 번역하지 않은 부분

- 영어 음성
- 회사·게임 타이틀 로고, 저작권 문구, "Licensed by Nintendo", 웹사이트 주소
- 거리 포스터·간판·그래피티 속 가게 이름과 고유명사, 월드 안의 STOP·DANGER 표지판
- 메뉴 아이콘의 "CLOSED" 도장
- 디스크 커버·디스크 읽기 오류 같은 시스템 메시지
- 크레딧의 사람 이름과 회사명

## 알려진 한계

- Dolphin에서 직접 확인한 범위는 언어 선택, 타이틀 메뉴, 인트로와 HTV 뉴스, 첫 전투, 일시정지 메뉴, 불러오기/저장 화면, 지도 화면입니다.
- 그 뒤 스토리 대사는 텍스트 단위로 검수했지만 끝까지 플레이해 보지는 못했습니다. 조작법 라벨과 레이스 HUD 그림은 게임 화면에서 확인하지 못했습니다.
- 실기 GameCube에서의 동작은 확인하지 못했습니다.

진행이 멈추거나 글자가 깨지는 곳이 있으면 이슈로 알려 주세요. 스크린샷과 장소를 함께 올려 주시면 빨리 고칠 수 있습니다.

## 재빌드

[docs/BUILD.md](docs/BUILD.md)를 참고하세요.
