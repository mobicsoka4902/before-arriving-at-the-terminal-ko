# Before Arriving at the Terminal 한글패치 — 작업 인계 메모

새 대화에서는 이 파일을 첨부하고 "인계 메모대로 이어서 하자"라고 하면 됨.
새 대화의 Claude는 **3. 새 대화 시작 순서**부터 따라 할 것.

---

## 1. 지금 상태

- 게임: 스팀 `Before Arriving at the Terminal` (人工くらげ, 일본어 전용 무료 호러 비주얼 노벨). 게임 폴더 `D:\Program Files (x86)\Steam\steamapps\common\baatt`
- 본편과 사이드 스토리가 **실행 파일·데이터가 따로** 있음 (`side_story\` 폴더).
- 번역 진행: 2026-11-28 기준 본편·사이드 스토리 전체 8502줄 1차 번역 완료(check bad 0), 본편·사이드 모두 게임 폴더에 반영됨.
- 그림 글자: 2026-11-29 본편 타이틀 로고 4장·장 제목 그림 4장·메뉴/설정/도움말 아틀라스 4장 한글화 완료, 게임 폴더에 반영됨.
- 2026-12-10 v1.1.0: 사이드 스토리 그림 글자 8장, 엔딩 크레딧(본편 13장, 사이드 4장), 본편 호버 카드 얼룩 정리. 작업은 Windows PC로 옮김 → **5. Windows 작업 환경** 참고.
- 2026-12-10 v1.1.1: 전체 정독 결과 오역 10줄(본편) 수정, 본편 data.unity3d만 다시 빌드(사이드·metadata는 v1.1.0과 같음).
- 남은 일: 유니티 설정 창 배너(ScreenSelector) 그림 정도.
- 2026-12-09 검수: 용어·말투·따옴표·맞춤법 자동 점검(검수 보고서 `REVIEW_2026-12-09.md`), 번역문 5줄 수정. **v1.0.1에 반영됨.**
- 사이드 스토리 원문은 CRLF 줄바꿈 → common.load_ko 가 side/ 키의 ⏎ 를 \r\n 으로 바꿈.
- 기술 문제는 모두 해결됨: 한글 표시(글꼴 교체), 단어 단위 줄바꿈(메타데이터 수정). 남은 건 번역과 그림 글자.

| 장면 (본편 main) | 줄 수 | 내용 |
|---|---|---|
| 1_HighSchool_a | 291 | 제1화 (고등학교, 순환버스) |
| 1_HighSchool_b | 306 | 제1화ｂ |
| 1_JuniorHighSchool_a | 339 | 제2화 (중학교, 히메) |
| 1_JuniorHighSchool_b | 175 | 제2화ｂ |
| 1_College | 307 | 제3화 (대학) |
| 1_PrimarySchool | 249 | 제4화 (초등학교) |
| 1_to_2 | 44 | 1부→2부 사이 |
| 2_HighSchool / 2_JuniorHighSchool / 2_College / 2_PrimarySchool | 822 / 744 / 503 / 976 | 2부 각 화 |
| 2_final | 3,150 | 최종장 (1.필드워크(2/3) 2.오픈 캠퍼스 3.긴 밤의 이야기 4.필드워크(3/3)) |
| 사이드 스토리 side: SideStory1 / SideStory2 | 239 / 357 | |

줄 수에는 화자 이름칸(name)과 장 제목(title)도 들어 있음. 전체 8,502줄.

### 그림 글자 (본편)
- `tools/title.py` → `img_ko/titlemenu_tiral_0*.png` (타이틀 로고 4장, 고운바탕). 빌드 때 이름으로 바꿔 넣고 DXT1로 저장.
- `tools/ui.py` → `img_ko/final_subtitle_0*.png` (장 제목 4장, Noto Serif KR) + `img_ko/atlas/<assets파일>_<path_id>.png` (아틀라스 4장).
  - `python3 tools/ui.py` = 장 선택 카드·버튼 아틀라스(resources.assets_4)만, `python3 tools/ui.py all` = 전부.
  - 아틀라스 원본 PNG·스프라이트 좌표: `img/atlas/` (rects.json). 이름이 같은 아틀라스가 둘이라 assets 파일+path_id로 구분.
  - 빌드는 형식 유지: fmt12 → DXT5(알파 유지), fmt10 → DXT1.
- 바꾼 것: 장 선택 카드(제1~4화·최종화, 보통/호버/완료), 타이틀로·창 숨기기·돌아가기·저장 후 돌아가기·닫기·나중에·공식 사이트로·기본값 버튼, 초기화 확인창, 두 손가락 탭 안내창, 키 조작 목록, 설정창 항목.
- 호버 카드 얼룩은 v1.1.0에서 `fill.py`(질감 이어 붙이기)로 정리함. `config_trial` 은 일본어 없음.

---

## 2. 원리

- 유니티 2019.2, IL2CPP. 대사는 `..._Data\data.unity3d`(LZ4 번들) 안 MonoBehaviour(타입트리 없음)에 장면별로 들어 있음.
- 장면 데이터 형식(`tools/parse.py`): 앞 28바이트 + 이름 문자열 + 명령 수 + [명령 종류(int), 문자열 수(int), 문자열들(키, 값 쌍)]. 문자열은 길이(int)+UTF-8+4바이트 정렬.
  - 종류 8/0 = 본문(`text`), 15 = 화자 이름칸(`value`), 16 = 장 제목(`name`,`color`), 1·2·3 = 그림, 12·13 = 소리, 7 = 대기.
  - 본문 앞의 `\n`(줄바꿈), `\u3000`(전각 공백 들여쓰기)는 화면 배치용이라 **그대로 유지**. 원문 `{漢字:よみ}` 는 후리가나 → 한국어에서는 없앰.
- 글꼴: 게임 글꼴(M+ 1p, 동적 폰트)에 한글이 없어서 `fonts/NanumGothic-BAATT.ttf` 로 통째로 바꿈. 나눔고딕에 없는 U+200B(폭 0), U+3000(전각 공백) 글자를 fontTools로 넣은 판.
- 줄바꿈: 게임은 공개 코드 HyphenationJpn(mattak)을 씀. "줄 맨 앞에 오면 안 되는 글자" 목록(HYP_FRONT)이 `global-metadata.dat` 의 문자열 리터럴이라, 여기에 한글 1만 1천여 자·호환 자모·`"'…~♪` 를 더한 새 문자열을 파일 끝에 붙이고 표의 길이·위치를 바꿈(`build.py` 의 `patch_meta`). → 한글 사이에서는 안 끊김.
  - 빌드할 때 본문의 띄어쓰기 뒤에 U+200B를 자동으로 넣음 → 띄어쓰기 자리에서 줄이 바뀌고, 다음 줄이 공백으로 시작하지 않음. **번역 파일에는 U+200B를 직접 넣지 말 것** (check.py가 잡음).
- 원본 파일: `/mnt/user-data/uploads/baatt/` 아래 (게임 폴더에서 불러온 것). 게임 폴더의 파일은 이미 고친 것이라, 새 대화에서 원본이 필요하면 **스팀 "게임 파일 무결성 확인"을 한 뒤** 불러와야 함. (또는 작업 압축에 원본이 없으니 주의)
- 되돌리기: 스팀 "게임 파일 무결성 확인".
- 설명서에 "게임 소프트웨어 자체 재배포 금지". 남에게 줄 때는 고친 data.unity3d를 통째로 주지 말고 바뀐 부분만 적용하는 패치 방식으로 만들어야 함 (개인 사용은 문제없음).

---

## 3. 새 대화 시작 순서

1. 게임 폴더 접근을 요청해 불러옴:
   - `KoreanPatch_work\BAATT_ko_work.zip` (이 작업 압축. 게임 폴더 안 `KoreanPatch_work`에 둠)
   - **원본** `data.unity3d`·`global-metadata.dat` 2쌍(본편, 사이드 스토리). 게임 폴더 것은 고친 것이므로 먼저 무결성 확인을 요청하거나, 사용자가 원본을 따로 보관했는지 물어볼 것.
2. 압축을 풀어 `/home/claude/baatt_ko` 에 두고, `tools/config.py` 의 `ORIG` 를 원본 위치로 맞춤 (폴더 구조: `ORIG/<본편_Data>/...`, `ORIG/side_story/<사이드_Data>/...`).
3. `pip install --break-system-packages UnityPy fonttools`
4. `python3 tools/status.py` 로 진행 확인.

### 번역 반복
1. `python3 tools/dump.py <장면이름> [개수]` → `키⇥종류⇥원문` (⏎=줄바꿈, □=전각 공백)
2. `batch/eNN_MM.py` 에 `KO={"키":"번역", ...}` 로 저장. ⏎·□ 그대로 써도 됨(읽을 때 바뀜). 줄 앞머리(⏎·□)는 원문과 똑같이. 문장 가운데의 전각 공백은 보통 띄어쓰기로.
3. `python3 tools/check.py` → `bad 0`
4. `bash tools/save.sh main` (또는 `side`) → `/mnt/user-data/outputs/baatt/<game>/` 에 `data.unity3d`, `global-metadata.dat`, 그리고 작업 압축.
5. 게임 폴더에 넣기: `global-metadata.dat`(3MB)는 `device_commit_files` 의 stagedPath로 바로, `data.unity3d`(220MB)는 25MB 제한 때문에 먼저 `SendUserFile` 로 보내 file_uuid를 받은 뒤 그 uuid로 commit. expectedMtimeMs는 `device_list_dir`로 확인.
   - 본편: `baatt\ビフォー・アライビング・アット・ザ・ターミナル_Data\data.unity3d`, `...\il2cpp_data\Metadata\global-metadata.dat`
   - 사이드: `baatt\side_story\ビフォー・アライビング・アット・ザ・ターミナル SideStory_Data\` 아래 같은 두 파일
6. 끝낼 때: 이 메모 1번 갱신, 작업 압축을 게임 폴더 `KoreanPatch_work\` 에 저장.

---

## 4. 번역 원칙

- 화자 "僕" → **나**, 서술은 "~했다/~다" 체. 대사 「」→ `"…"`, 『』→ `'…'`, 〈〉는 그대로.
- 숫자는 반각(２→2), 원문 `○○` 그대로.
- 사용자에게 하는 설명은 우리말로만, 호칭 쓰지 않기.

### 이름·용어 (계속 추가)
- 2부 추가: シュウ兄→슈 오빠, サト兄→사토 오빠, 綾子さん/アヤ子→아야코 씨/아야코(=우오즈미 씨 본명), 魚住さん→우오즈미 씨, 岸くん→기시 군, おばさん→아주머니, 大ばあちゃん→왕할머니(1부·2부 통일, 2026-12-09 검수), 本宅→본댁, おいてけの森→오이테케 숲, 輪になってる鳥居→고리 모양 도리이, 姉さんビル→누나 빌딩(누/나 글자 맞춤), 終助詞 ね/よ→'ne'/'yo' 로마자, しりとり 시작어 きつね→여우.
- 2부 名 칸의 母さん→엄마, 地の文の母→어머니.
- 根津(ねづ) 선배 → **네즈 선배** (여, 친구의 여자친구, 한 학년 위). 주인공→네즈 해요체, 네즈→주인공 반말("너").
- 友人 → **친구** (주인공의 소꿉친구, 오컬트광). 화자 이름칸 표기 シュウ → **슈**. 주인공↔친구 반말("그 녀석", "너").
- ヒメ → 히메, 魚住さん → 우오즈미 씨, 綾子さん/アヤ子 → 아야코(씨) (=우오즈미 씨 본명), 姉さん → 누나, 母さん → 엄마, 運転手 → 운전기사, 女の人 → 여자.
- 大学循環バス → 대학 순환버스, 右回り/左回り → 오른쪽 순환/왼쪽 순환, 公務員宿舎 → 공무원 숙소, 神隠し → 가미카쿠시, 心霊スポット → 심령 스폿, ペデストリアンデッキ → 보행자 데크, 合宿所 → 합숙소, 大学会館 → 대학회관.
- 장 제목: 第一話 → 제1화 (第一話ｂ → 제1화 b).
- 무대는 이바라키현 쓰쿠바시(つくば). 지명은 일본어 읽기대로(春日 가스가, 並木 나미키, 天久保 아마쿠보, 土浦 쓰치우라 …).

---

## 5. Windows 작업 환경 (v1.1.0부터)

- 폴더: `C:\baatt_build\repo`(저장소), `C:\baatt_build\orig`(원본 4개, MD5는 `한글패치_적용.bat` 세 번째 칸), `C:\baatt_build\cache`(원본 그림 캐시, 저장소 밖), `C:\baatt_build\xd`(xdelta 작업), `C:\baatt_build\verify`(적용 시험).
- `tools/config.py` 의 `W`, `ORIG`, `CACHE` 가 위 경로를 가리킴. 실행은 `PYTHONUTF8=1 PYTHONIOENCODING=utf-8` 을 켜고.
- 필요한 것: Python 3.11, `UnityPy 1.25.4`, `fonttools`, `opencv-contrib-python-headless`, `numpy`, `Pillow`. 그림 글꼴은 Windows에 든 `NotoSansKR-VF.ttf`, `NotoSerifKR-VF.ttf`(가변 글꼴, 굵기 지정)와 고운바탕.

### 그림 도구
- `imgsrc.py`: 원본 번들에서 텍스처·스프라이트 좌표를 뽑아 `CACHE/img/<main|side>/` 에 저장. `tex`, `sprite`, `find_sprite`, `by_name`.
- `fill.py`: `patch_fill` — 글자 지운 자리를 주변 질감 조각으로 채움(거친 질감 카드, 사진 위 글자).
- `ui.py`: 본편 아틀라스·장 제목. 호버 카드는 `Canvas.erase_tex`.
- `side_ui.py`: 사이드 스토리 타이틀(로고 다시 합성), SS1/SS2 카드, 버튼, 설정창, 키 목록, 안내창 → `img_ko/side/atlas/<assets>_<id>.png`.
- `credits.py`: 엔딩 크레딧. 게임이 실제로 쓰는 것은 본편 `endcredit_v09_01~13`(14tobecontinued, trial_* 은 안 씀), 사이드 `endcredit_ss_01~04`(배경 아틀라스 resources.assets 25·3·19 안). 역할 이름·문장만 한국어, 이름·곡명·참고문헌은 원문. 흰 바탕(W), 검은 바탕 빛 번짐(B), 사진 위(P) 세 방식.
- `build.py`: `img_ko/atlas/`(본편), `img_ko/side/atlas/`(사이드)에 `<assets>_<path_id>.png` 가 있으면 그 텍스처를 바꿈. 본편은 `img_ko/<텍스처 이름>.png` 도 봄. 형식 유지(fmt10→DXT1, fmt12→DXT5, fmt4→RGBA32).

### 릴리스
1. `python tools/check.py`, `python tools/review.py`, `cd tools && python build.py side main`
2. `python -I tools/release.py`: xdelta 4개 만들고 왕복 확인 → bat 네 번째 칸(새 MD5) 교체 → 검증 폴더 준비 → zip. bat 다섯 번째 칸은 바로 앞 판의 MD5("이전 버전 한글패치" 안내용).
3. 검증 폴더 적용 시험도 release.py가 함 (한글 이름 bat는 cmd에 바로 안 넘어가서 `apply.bat` 으로 복사해 돌림).

### 게임 실행
- exe를 바로 켜면 Steam 재실행(Curl error 42) 뒤 꺼짐 → Steam 라이브러리 "플레이"에서 "Before Arriving at the Terminal 플레이" 또는 "SideStory 플레이"를 고름. 처음에 유니티 설정 창이 뜸.
- 게임 안 클릭은 한 번으로 잘 안 먹어서 더블클릭. M 키 = 메뉴.
