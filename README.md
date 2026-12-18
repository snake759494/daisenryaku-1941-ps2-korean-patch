# 대전략 1941 ~역전의 태평양~ PS2 한글패치

PS2 일본판 **大戦略1941 ～逆転の太平洋～ (SLPS-20228)**용 비공식 한국어 패치입니다. 메뉴·브리핑·병기명·시나리오 30개·전투 메시지·도움말과 그림 글자, 동영상 자막까지 한국어로 바꿨고 직접 만든 **16:9 와이드 패치**를 함께 제공합니다. 현재 배포판은 **v1.0 (2026-12-18)**입니다.

[패치 다운로드](https://github.com/snake759494/daisenryaku-1941-ps2-korean-patch/releases/latest) · [16:9 와이드 패치](#169-와이드-패치-pcsx2) · [기술 설명](docs/TECHNICAL.md) · [재빌드](docs/BUILD.md) · [변경 기록](CHANGELOG.md) · [권리 안내](RIGHTS.md)

릴리즈 첨부 파일은 한글패치 **Daisenryaku_1941_KO_v1.0.xdelta**와 와이드 패치 **SLPS-20228_C878FD5A.pnach**(한글판용), **SLPS-20228_DC7AC5A7.pnach**(일본 원본용) 세 개입니다. 원본 및 완성 BIN, 추출한 게임 파일, 글꼴 파일, 외부 실행 파일은 포함하지 않습니다.

![타이틀](docs/images/01_title.jpg)

## 게임 소개 및 대상 버전

「대전략 1941 ~역전의 태평양~」은 사미가 2002년 일본에서 낸 턴제 전략 시뮬레이션으로, 개발은 시스템소프트 알파가 맡았습니다. 태평양 전쟁을 무대로 일본군을 지휘해 진주만부터 미국 본토까지 이어지는 **30개 시나리오**의 캠페인을 진행합니다. 헥스 맵 위에서 전투기·함선·전차·보병을 생산·배치하고, 거점을 점령해 수입을 늘리며, 기술력 지원으로 병기를 개조·개발합니다. 실제 역사와 다른 「역전」 전개도 준비되어 있습니다.

## 적용할 원본

| 확인 대상 | 값 |
| --- | --- |
| 원본 파일 | `Daisenryaku 1941 - Gyakuten no Taiheiyou (Japan).bin` (MODE2/2352, 단일 트랙) |
| 원본 크기 | 336,825,216 바이트 |
| 원본 MD5 | `be535261434be16167545cf440c9a1be` |
| 원본 SHA-256 | `df2c16d383182885985748c29f08daed8d049782ded9b5e133c2b051be9a14a6` |
| xdelta 크기 | 79,385,515 바이트 |
| xdelta SHA-256 | `fb325aad6f2b024ddd2fd10e271e7f02d19f709fb0a8f4b099cd58cc130607a9` |
| 완성 BIN 크기 | 336,825,216 바이트 (원본과 같음) |
| 완성 BIN MD5 | `287b419fb35af3073985f2eba18ba57f` |
| 완성 BIN SHA-256 | `c00b7f8b1265efe4f32386b20d20298b668293c1e43a651f9fc70f357300d6cc` |

원본 게임 파일은 사용자가 별도로 준비해야 합니다. 다른 패치가 적용된 BIN 에 덧씌우지 말고 항상 위 원본에 적용하세요. CHD 는 BIN/CUE 로 바꾼 뒤 적용해야 합니다.

## 패치 적용 방법

1. 릴리즈에서 `Daisenryaku_1941_KO_v1.0.xdelta`를 받습니다. 동영상 자막을 넣어서 압축하지 않은 패치가 약 79MB 입니다.
2. xdeltaUI 의 **Apply Patch** 탭에서 **Patch** 에 xdelta 파일, **Source File** 에 원본 BIN, **Output File** 에 `Daisenryaku 1941 - Gyakuten no Taiheiyou (Korean).bin`을 지정하고 **Patch** 를 누릅니다.
3. 원본 CUE 를 복사해 `Daisenryaku 1941 - Gyakuten no Taiheiyou (Korean).cue`로 이름을 바꾸고, 안의 `FILE "...(Japan).bin"`을 `FILE "...(Korean).bin"`으로 고칩니다.
4. 결과 BIN 의 해시를 위 표와 비교한 뒤 CUE 를 PCSX2 에서 엽니다.

명령줄에서는 다음과 같이 적용합니다.

```powershell
.\xdelta3.exe -d -s '.\Daisenryaku 1941 - Gyakuten no Taiheiyou (Japan).bin' '.\Daisenryaku_1941_KO_v1.0.xdelta' '.\Daisenryaku 1941 - Gyakuten no Taiheiyou (Korean).bin'
```

원본·패치·결과 해시를 자동 검사하는 도구도 있습니다(Python 3 필요).

```powershell
python tools/apply_release.py --xdelta '.\xdelta3.exe' --source '.\Daisenryaku 1941 - Gyakuten no Taiheiyou (Japan).bin' --patch '.\Daisenryaku_1941_KO_v1.0.xdelta' --output '.\Daisenryaku 1941 - Gyakuten no Taiheiyou (Korean).bin'
```

패치판은 실행 파일이 달라 원본판 세이브 스테이트를 쓸 수 없습니다. 이어 하기는 게임 안 메모리 카드 저장으로 하세요.

## 16:9 와이드 패치 (PCSX2)

게임 옵션에 와이드 화면 설정이 없고 PCSX2 공식 패치 모음에도 이 게임용 패치가 없어, **직접 만든 16:9 패치**를 함께 배포합니다. 쓰지 않아도 한글패치는 그대로 작동합니다.

1. 한글패치판은 `SLPS-20228_C878FD5A.pnach`, 일본 원본은 `SLPS-20228_DC7AC5A7.pnach`를 PCSX2의 `patches` 폴더에 넣습니다. 파일 이름을 바꾸지 마세요.
2. PCSX2 게임 목록에서 게임을 오른쪽 클릭 → **속성 → 패치**에서 **Widescreen 16:9**를 켭니다.
3. 게임을 완전히 종료한 뒤 다시 실행합니다.

- 게임이 그리는 모든 2D 요소를 가로로 3/4 크기로 줄여 그리므로, 16:9 로 늘려도 글자와 헥스가 찌그러지지 않습니다.
- 맵(헥스 크기 「대」)은 가로 **10칸 → 14칸**으로 넓어져 화면 전체를 채웁니다.
- 헥스 크기 「소」(게임 한계 15칸)와 브리핑·메뉴·동영상 화면은 가운데 4:3 영역에 원래 비율로 나옵니다.

| | |
| --- | --- |
| ![16:9 와이드 맵](docs/images/08_wide_1.jpg) | ![16:9 와이드 메뉴](docs/images/09_wide_2.jpg) |

## 작업 내용과 범위

| 구분 | 내용 |
| --- | --- |
| 메뉴·창 | 브리핑·맵 메뉴·확인창·옵션 설명·상황표·저장/로드 |
| 시나리오 | 30개 시나리오의 작전명·브리핑·승리 조건·성공/실패 문장, 엔딩, 달성률 |
| 병기·부대 | 병기명·병기 타입·무장·기술 이름, 병기 데이터베이스, 부대표·부대 상세 |
| 전투 | 전투·점령·레벨업·기술 획득 메시지, 지형 이름 |
| 그림 글자 | 원본 글자 영역의 위치·크기를 재서 서울한강체·나눔스퀘어네오로 다시 그림. 아주 작은 글자만 갈무리 |
| 부대명 입력 | 일본어 글자판을 한글 글자판(한글·상용1·상용2·영수)으로 바꿈 |
| 동영상 | 오프닝·뉴 게임·스태프롤 영상 한글 자막 |
| 타이틀 | 로고는 가리지 않고 아래에 한글 제목 자막 |
| 와이드 | 직접 만든 PCSX2용 16:9 패치 |
| 번역하지 않은 것 | 타이틀·영상 로고, 스태프롤 인명·회사명, 오프닝 배경 장식 한자·함명 |

번역 규칙은 [translation/conventions.md](translation/conventions.md)에 있습니다.

## 스크린샷

| | |
| --- | --- |
| ![타이틀 메뉴](docs/images/02_menu.jpg) | ![브리핑](docs/images/03_briefing.jpg) |
| ![기술력 지원](docs/images/04_tech.jpg) | ![진영 정보](docs/images/05_force.jpg) |
| ![부대표](docs/images/06_units.jpg) | ![맵 메뉴](docs/images/07_map.jpg) |

## 검증 범위와 제한

- 원본 BIN → xdelta → 결과 BIN 의 바이트 단위 일치.
- PCSX2 에서 치트로 시나리오를 넘겨 가며 30개 시나리오의 브리핑과 성공·실패 문장, 엔딩, 저장/로드, 생산, 탑재/발진, 전투, 레벨업, 점령, 맵 메뉴 전 항목, 부대명 입력을 확인.
- 개조 기술 획득 창은 정상 조건으로 띄우지 못해 메모리를 바꿔 강제로 띄운 화면으로만 확인.
- 와이드 패치는 pnach 만으로 부팅부터 적용되는 것과 맵 확장·스크롤을 확인. 전투 장면과 헥스 「소」 모드는 와이드 상태로 확인하지 못함.

**처음부터 끝까지 이어서 플레이하지는 않았고, 실기 PS2 검증도 하지 않았습니다.** 오류 제보에는 패치 버전, PCSX2 버전, 화면과 재현 순서를 적어 주세요. 게임 BIN 이나 추출 파일은 첨부하지 마세요.

## 저장소 구성 및 권리

- `trans/`: 한국어 번역, `translation/`: 번역 규칙
- `tools/`: 제작·검사 도구와 패치 적용(`apply_release.py`)
- `patches/`: PCSX2용 16:9 와이드 패치
- `docs/`, `validation/`, `LICENSES/`: 문서, 해시 기록, 글꼴 라이선스

이 프로젝트는 공식 한국어판이 아니며 권리자의 지원·승인을 뜻하지 않습니다. [글꼴 출처](docs/FONT_CREDITS.md)와 [권리 안내](RIGHTS.md)를 참고하세요.
