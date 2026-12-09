# Before Arriving at the Terminal 비공식 한국어 패치 v1.1.0

개인이 만든 무료·비영리 팬 한국어 패치입니다.
원작자 人工くらげ와 공식 배포처가 제작하거나 승인한 공식 제품이 아닙니다.
게임 및 원작 관련 권리는 해당 권리자에게 있습니다.

> 게임 본편이 필요합니다. Steam에서 무료로 받을 수 있습니다.

## 원작 게임

人工くらげ가 만든 일본어 호러 비주얼 노벨입니다. 교외 도시를 무대로 한 짧은 이야기들로 이루어져 있으며,
본편과 사이드 스토리를 함께 플레이할 수 있습니다.

- Steam: https://store.steampowered.com/app/1151060/

## 번역 범위

- 본편·사이드 스토리 대사 전체 (8,502줄, 화자 이름·장 제목 포함)
- 한글로 다시 그린 그림 (본편·사이드 스토리): 타이틀 로고, 장 선택 카드, 최종장 장 제목, 메뉴 버튼, 설정창, 키 조작 목록, 안내창
- 엔딩 크레딧 (본편 13장, 사이드 스토리 4장): 역할 이름과 안내 문장을 한국어로. 사람·단체 이름, 곡명, 참고문헌은 원문 그대로
- 한글 글꼴(나눔고딕), 한글이 단어 중간에서 끊기지 않도록 줄바꿈 규칙 수정

## 번역 방식

이 패치의 번역은 AI(Claude)로 만든 뒤, 게임 화면에서 직접 확인하며 고쳤습니다.
어색하거나 틀린 문장이 있으면 Issues로 알려 주세요.

## 지원 환경

- Steam판 (Windows), 2026년 11월 기준 버전
- 게임이 업데이트되면 패치가 맞지 않을 수 있습니다. 적용 프로그램이 원본 파일을 확인한 뒤에만 적용합니다.

## 설치

1. [Releases](https://github.com/mobicsoka4902/before-arriving-at-the-terminal-ko/releases/latest)에서 `BAATT_ko_v1.1.0.zip`을 받습니다. (저장소의 [`release/BAATT_한글패치_v1.1.0.zip`](release/BAATT_한글패치_v1.1.0.zip)과 같은 파일)
2. 압축을 게임 폴더(`baatt`)에 풉니다.
   - 게임 폴더: Steam 라이브러리에서 게임 우클릭 → 관리 → 로컬 파일 보기
   - 보통 `C:\Program Files (x86)\Steam\steamapps\common\baatt`
3. 게임 폴더에 생긴 `한글패치_적용.bat`을 실행합니다.
   - 본편과 사이드 스토리 파일 4개에 차례로 적용하고, 결과가 맞는지 확인합니다.
4. 게임을 켜면 바로 한국어로 나옵니다. 세이브 데이터는 그대로 쓸 수 있습니다.

v1.0.0이나 v1.0.1을 이미 적용했다면 먼저 Steam에서 "게임 파일 무결성 확인"으로 원래대로 돌린 뒤 적용해 주세요.

"원본 파일과 다릅니다"라고 나오면 Steam에서 게임 우클릭 → 속성 → 설치된 파일 → "게임 파일 무결성 확인"을 한 뒤 다시 실행해 주세요.

### 삭제

Steam에서 "게임 파일 무결성 확인"을 하면 원래대로 돌아갑니다.

## 패치 방식

게임 데이터 전체를 배포하지 않고, 원본과 바뀐 부분의 차이(xdelta)만 담았습니다.

| 파일 | 대상 |
|---|---|
| `korean_patch/main_data.xdelta` | 본편 `data.unity3d` (대사, 글꼴, 그림) |
| `korean_patch/main_meta.xdelta` | 본편 `global-metadata.dat` (줄바꿈 규칙) |
| `korean_patch/side_data.xdelta` | 사이드 스토리 `data.unity3d` |
| `korean_patch/side_meta.xdelta` | 사이드 스토리 `global-metadata.dat` |
| `korean_patch/xdelta3.exe` | xdelta 3.1.0 (GPL v2, `xdelta3_README.txt` 참고) |

## 알려진 문제·번역하지 않은 부분

- 게임을 켤 때 나오는 유니티 설정 창(해상도 선택)의 배너 그림은 일본어 그대로입니다.
- 엔딩 크레딧의 사람·단체 이름, 곡명, 참고문헌은 원문 표기를 그대로 두었습니다.

## 글꼴

- 게임 안 글꼴: 나눔고딕 (SIL Open Font License)
- 그림 글자: 고운바탕, Noto Sans/Serif KR (SIL Open Font License)

## 폴더 구성

| 폴더 | 내용 |
|---|---|
| `release/` | 설치용 압축 (적용 bat + korean_patch) |
| `korean_patch/`, `한글패치_적용.bat` | 압축과 같은 내용 |
| `translation/` | 번역문(`batch/`), 원문 목록(`src/`), 한글 그림(`img_ko/`), 글꼴, 빌드·검수 도구, 작업 메모(`BUILD_NOTES.md`), 검수 보고(`REVIEW_*.md`) |

## 변경 기록

- v1.1.0 — 사이드 스토리 그림 글자 한글화, 엔딩 크레딧 한글화, 본편 장 선택 카드(마우스 올림) 글자 주변 얼룩 정리
- v1.0.1 — 번역 검수 반영 (5줄 수정)
- v1.0.0 — 첫 공개판
