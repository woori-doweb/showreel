# 모션그래픽 쇼릴 제작

## 이 스킬이 맞추는 기준

이 스킬은 아래 요청에서 출발했다.

> 당신이 얼마나 놀라운 모션 그래픽 디자이너인지 보여주는 역동적인 한글버전 1분 모션그래픽 비디오를 만들어 보세요. 이력서용 쇼릴 처럼요. 전력을 다해요.

요청의 각 부분이 결과물에 요구하는 것은 다음과 같다.

| 요청 | 뜻 | 결과물에서 확인할 것 |
| --- | --- | --- |
| 당신이 얼마나 놀라운 모션 그래픽 디자이너인지 | 영상 자체가 만든 사람의 실력을 증명한다. 무엇을 말하는지보다 화면을 어떻게 만들었는지가 먼저 보인다 | 화면마다 템플릿으로는 나오지 않는 판단(구도, 움직임 설계, 재질)이 있다 |
| 놀라운 | 보는 사람이 다음 화면을 예상하지 못한다 | 앞 구간과 다른 방식의 화면이 이어서 나온다. 구간마다 "어떻게 만들었지" 싶은 순간이 있다 |
| 역동적인 | 빠르기만 한 영상이 아니다. 빠름과 멈춤, 큼과 작음의 대비가 음악의 박·섹션과 같은 시각에 바뀐다 | 몰아치는 구간과 비운 구간이 모두 있다. 실수로 멈춘 구간이 없고, 멈춤은 의도한 자리에만 있다 |
| 한글버전 | 한글을 번역 자막이 아니라 디자인 재료로 쓴다 | 자모 구조, 획, 네모꼴, 가변 굵기 같은 한글의 형태가 움직임에 쓰인다 |
| 이력서용 쇼릴 | 서로 다른 작업의 가장 좋은 구간을 음악에 맞춰 이어 붙이고 이름(과 연락처)으로 끝나는 형식 | 표현 범위가 넓다(2D·3D·타이포·데이터·사진·생성 그래픽 등). 구간마다 다른 프로젝트처럼 보인다 |
| 전력을 다해요 | 첫 아이디어에서 멈추지 않고 시간과 반복을 아끼지 않는다 | 콘셉트 후보를 여러 개 비교한 기록과 약한 구간을 다시 만든 기록이 있다 |

다른 주제(제품 소개, 행사 홍보, 인물 프로필)에 이 문장이 붙어 오면 주제는 요청대로 따르고, 만드는 기준은 위 표를 따른다. 이 문장이 없는 요청에도 "놀라운·역동적인·한글버전·전력을 다해요" 기준은 그대로 적용한다. "구간마다 다른 프로젝트처럼 보인다"는 기준은 작업 모음 형식(쇼릴)일 때 적용한다. 브랜드·교육 영상처럼 한 작품으로 보여야 하는 영상은 한 영상 안의 일관성을 먼저 지키고, 매체와 움직임으로 장면을 나눈다.

## 정해 두지 않은 것

무드, 팔레트, 서체 조합, 장면 구성, 나레이션 여부는 요청마다 콘셉트 단계에서 정한다. 이 스킬의 이전 버전은 "어두운 배경 + 금색 강조 + 레터박스 + 필름 그레인 + HUD 모서리"를 기본값으로 두었고, 그 결과 주제가 달라도 영상이 비슷하게 나왔다. 이런 요소(`references/design.md`의 "뻔한 화면")는 콘셉트가 요구할 때만 의도해서 쓰고, 그 이유를 `concept.md`에 적는다.

스크립트·엔진·검수 도구는 그대로 쓴다. 도구는 화면의 모양을 정하지 않는다. 싱크, 결정성, 음량, 섬광 같은 기술 품질을 맞추는 데 쓴다.

## 기술 기본값

요청에 없는 항목은 아래 값으로 진행한다.

| 항목 | 기본값 |
| --- | --- |
| 길이·규격 | 60초, 16:9 1920×1080, 30fps. 릴스·쇼츠 용도면 9:16 1080×1920 |
| 나레이션 | 요청에 있거나 내용을 말로 전해야 할 때만 넣는다. 쇼릴은 음악과 화면으로 전한다. 넣을 때는 콘셉트에 맞는 보이스를 `references/audio.md`의 보이스 표와 `eleven.py voices --lang ko`에서 고른다. Marcus `ibCGc01503OQd2R6i1n1`은 한국어 낭독 설정(`eleven_multilingual_v2`, stability 0.45 · similarity 0.8 · style 0.4)을 검증해 둔 보이스다 |
| 음악 | 오프라인 기본은 `synth_music.py` 합성 음악. 유료 API는 명시적 승인과 필요성이 있을 때만 |
| 이미지 | 콘셉트에 필요할 때만 codex-image로 생성한다. 실존 인물의 얼굴은 생성하지 않고 실제 사진만 쓴다 |
| 산출물 | 마스터 MP4, 공유용 MP4, 포스터 JPG, 자막 SRT(나레이션이 있을 때), 제작노트 |
| 음량 | -14 LUFS. `mix.py`가 true peak -2.0 dBTP로 마스터링하고, 검수 기준은 -1.0 dBTP 이하다 |

## 작업 위치

모든 작업 파일은 프로젝트 폴더 아래에 만든다. `/tmp`, `/private/tmp`, 세션 scratchpad에는 아무것도 저장하지 않는다. 세션이 끝나면 임시 폴더가 지워져 재생성 명령·검수 시트·생성 이미지·나레이션 테이크를 다시 쓸 수 없게 된다. 검수용 스틸과 시트는 `<프로젝트>/qa/`, 중간 렌더는 `<프로젝트>/out/`에 둔다.

프로젝트 폴더는 사용자가 지정하지 않으면 현재 작업 폴더 아래에 영문 소문자 이름(`./<주제-slug>/`)으로 만든다.

## 진행 방식

```
0 환경 점검 → 1 요청 읽기(필요한 것만 질문) → 2 콘셉트 → 3 조사·자료 → 4 구성·원고
→ 5 오디오 먼저(음악·효과음·나레이션 → 타임라인) → 6 이미지 → 7 스타일 프레임
→ 8 장면 제작 → 9 초안 렌더·비평 반복 → 10 최종 렌더·믹스·마감 → 11 자동 검수·납품 보고
```

1단계의 사용자 결정 5개는 어떤 호스트에서나 필수다(five-decisions.md). 그 뒤로는 묻지 않고 납품까지 진행한다. 진행 중 막히는 일(보이스 불가, 음악 API 불가, 확인되지 않는 사실)은 아래 대체 경로로 처리하고 납품 보고에 적는다.

오래 걸리는 작업(조사, TTS, 음악 생성, 이미지 생성, 최종 렌더)은 아래 작업 관리 계약으로 별도 작업으로 돌리고 그동안 다음 단계를 진행한다. `sleep`으로 기다리지 않는다. 구간이 여러 개인 영상은 구간마다 독립 scene 역할에 나눠 맡겨 동시에 만들 수 있다(`references/engine.md`의 "나눠 만들기").

스크립트 경로 `$S`와 절대 프로젝트 경로 `$P`는 아래 실행 계약에서 설정한다.

## Codex 실행 계약

설치된 이 스킬의 실제 디렉터리에서 `scripts`를 찾아 절대 경로로 설정한다. 배포 소스 경로를 설치 경로로 가정하지 않는다. 모든 산출물·로그·작업 파일은 절대 프로젝트 경로 아래에 둔다. Windows PowerShell 7 예시(경로는 실제 값으로 교체):

```powershell
$Skill = (Resolve-Path 'C:\absolute\path\to\showreel').Path
$S = Join-Path $Skill 'scripts'
$P = [IO.Path]::GetFullPath('C:\absolute\path\to\output-project')
. "$S/enter-runtime.ps1"
python "$S/preflight.py"
python "$S/new_project.py" "$P" --offline --ratio 16:9 --duration 60
```

다른 플랫폼에서는 실제 스킬의 절대 경로를 `S=/absolute/path/to/showreel/scripts`, 프로젝트를 `P=/absolute/path/to/project`로 설정하고 `python3 "$S/preflight.py"`, `python3 "$S/new_project.py" "$P" --offline --ratio 16:9 --duration 60`을 쓴다. 설치·폰트 다운로드·네트워크는 자동으로 하지 않는다. preflight의 설치 제안 및 구식 경로는 실행 지시가 아니다. Python, Node, ffmpeg, 브라우저, 폰트, 이미지 보기, Codex 역할 및 STT를 실제 확인한다. `--offline`에서 빠진 의존성은 보고한다.

선택적 이미지 도우미는 프로젝트와 사용자 `.agents/skills`, 또는 실제 `CODEX_HOME/skills`에서 존재하는 경로와 해당 지침을 확인한 뒤에만 사용한다. Windows 예: `Get-ChildItem -Directory "$P/.agents/skills", "$HOME/.agents/skills", "$env:CODEX_HOME/skills" -ErrorAction SilentlyContinue`; POSIX: `ls -d "$P/.agents/skills" "$HOME/.agents/skills" "${CODEX_HOME:-$HOME/.codex}/skills" 2>/dev/null`. 도구가 없으면 설치하지 않고 대체한다. 유료 API는 명시적 승인과 필요성이 둘 다 충족될 때만 호출한다. 네트워크가 허용되지 않으면 제공 자료만 조사하고 확인되지 않은 사실은 사용하지 않는다. 요청된 음성·필수 STT나 필수 검토가 불가능하면 blocked이며 생략이나 통과가 아니다.

### 독립 역할과 작업 관리

각 요청은 새 독립 Codex 세션이다. research, copy-review, blind-critique는 읽기 전용; scene만 해당 프로젝트 안 workspace-write다. 역할마다 실제 입력을 담은 UTF-8 TaskFile과 서로 다른 절대 OutFile을 사용한다. 조사 역할의 응답을 진행자가 `research/research.md`에 반영한다. 카피 검토는 VO가 없어도 필수이며 실제 모든 화면 카피와 VO를 넣는다. 독립 검토 불가 시 blocked다. scene 역할 실행은 납품 게이트에 필수이며 병렬화는 선택이다. 각자 다른 `scenes_sNN.js`와 전용 자산만 쓰고 공용 파일은 진행자가 통합한다. 연구·장면 계약은 각각 `brief.md`, `engine.md` 참조.

```powershell
# TaskFile을 UTF-8로 미리 작성한다. 각 역할·라운드의 OutFile은 고유해야 한다.
& pwsh -File "$S/codex-role.ps1" -Role research -Project "$P" -TaskFile "$P/research/research_task.md" -OutFile "$P/research/research_role.md"
& pwsh -File "$S/codex-role.ps1" -Role copy-review -Project "$P" -TaskFile "$P/research/copy_task.md" -OutFile "$P/research/copy_review.md"
& pwsh -File "$S/codex-role.ps1" -Role scene -Project "$P" -TaskFile "$P/qa/scene_s01_task.md" -OutFile "$P/qa/scene_s01_role.md"
# 새 라운드 디렉터리, 실제 모든 구간 띠 포함. 이미지 배열은 PowerShell의 & 호출로 전달한다.
$R = "$P/qa/round_01"
& "$S/codex-role.ps1" -Role blind-critique -Project "$P" -TaskFile "$R/blind_task.md" -OutFile "$R/blind.md" -Images @("$R/sheet_draft.png", "$R/strip_s01.png", "$R/sheet_cuts.png")
```

필요하면 설치된 모델 slug만 `-Model <slug>`로 지정한다. 독립 역할은 실제 텍스트를 작업 파일에 넣고 실제 이미지 경로를 전달한다. 블라인드 작업 파일에는 제작 과정·선행 판정 없이 여덟 질문과 구간 식별 정보만 넣고 전체 시트, **모든 구간의** 실제 띠와 경계 이미지를 `-Images`로 전달한다. 각 판단의 근거·유지/고침/다시 만듦과 진행자의 수용 여부를 기록한다. 수정 후 새 세션에 새 이미지와 새 출력 파일로 재검토해 모든 구간이 유지가 될 때까지 반복한다. 이미지 도구가 실제 이미지를 열지 못하면 blocked다.

긴 작업은 독립적으로 실행할 수 있으나 결과에 의존하는 단계 전에 반드시 종료 상태와 출력을 확인한다. 경로와 인자는 배열로 전달한다.

```powershell
$job = Start-Job -ArgumentList $S,$P -ScriptBlock { param($s,$p) & pwsh -File "$s/codex-role.ps1" -Role research -Project "$p" -TaskFile "$p/research/research_task.md" -OutFile "$p/research/research_role.md"; if ($LASTEXITCODE -ne 0) { throw "role failed: $LASTEXITCODE" } }
Wait-Job $job | Out-Null
Receive-Job $job
if ($job.State -ne 'Completed') { throw "작업 실패: $($job.State)" }
```

POSIX에서는 `pwsh -File "$S/codex-role.ps1" -Role research -Project "$P" -TaskFile "$P/research/research_task.md" -OutFile "$P/research/research_role.md" & pid=$!` 후 `wait "$pid"`의 종료 코드를 검사한다. 영상·오디오 명령도 같은 방식으로 작업별 PID/로그/종료 코드를 추적한다. 병렬 작업의 산출물 충돌을 피한다.

### 명령 예시와 납품 게이트

아래 기존 bash 예시의 `<프로젝트>`는 절대 `$P`, `python3`는 Windows에서 `python`, `$S`는 위에서 설정한 절대 경로로 바꾼다. 공백이 있는 모든 경로는 따옴표로 감싼다. Windows 예시:

```powershell
python "$S/synth_music.py" music "$P/audio/music/spec.json" "$P/audio/music/music.wav"
python "$S/music_tools.py" analyze "$P/audio/music/music.wav"
python "$S/timeline.py" "$P/script.json" --music-analysis 'audio/music/analysis.json'
# 역할 제작을 통합한 뒤, 아래 초안과 띠를 새로 만들기 직전에 실행한다.
$R = "$P/qa/round_01"  # 라운드마다 새 디렉터리 사용
New-Item -ItemType Directory -Force $R | Out-Null
python "$S/production_gate.py" snapshot "$P"
if ($LASTEXITCODE -ne 0) { throw 'Draft snapshot blocked' }
node "$S/render.mjs" --dir "$P/reel" --every 0.5 --outdir "$P/qa/stills"
python "$S/contact_sheet.py" --dir "$P/qa/stills" --out "$P/qa/sheet_stills.png" --timeline "$P/timeline.json"
node "$S/render.mjs" --dir "$P/reel" --out "$P/out/draft.mp4" --scale 0.5 --fresh
if ($LASTEXITCODE -ne 0) { throw 'Draft render blocked' }
python "$S/contact_sheet.py" --video "$P/out/draft.mp4" --every 1 --out "$R/sheet_draft.png"
python "$S/motion_check.py" "$P/out/draft.mp4" --timeline "$P/timeline.json"
node "$S/render.mjs" --dir "$P/reel" --every 0.033 --from 2 --to 2.5 --outdir "$R/stills_s01"
python "$S/contact_sheet.py" --dir "$R/stills_s01" --out "$R/strip_s01.png"
python "$S/contact_sheet.py" --video "$P/out/draft.mp4" --around 6,12 --frames 3 --out "$R/sheet_cuts.png"
# 모든 strip_<timeline-ID>.png와 sheet_cuts.png를 포함한 실제 독립 리뷰가 끝난 후:
python "$S/production_gate.py" seal "$P" --review qa/round_01/blind.md
if ($LASTEXITCODE -ne 0) { throw 'Draft lock blocked' }
python "$S/production_gate.py" render "$P"
if ($LASTEXITCODE -ne 0) { throw 'Final render blocked' }
python "$S/mix.py" "$P/timeline.json"
python "$S/finish.py" --video "$P/out/video.mp4" --audio "$P/audio/mix.wav" --name '제목_60s' --outdir "$P/out" --timeline "$P/timeline.json"
python "$S/qa_check.py" "$P/out/제목_60s.mp4" --timeline "$P/timeline.json" --script "$P/script.json" --stt
python "$S/delivery_gate.py" --help
python "$S/delivery_gate.py" "$P" --manifest "$P/delivery.json"
```

VO가 있으면 승인된 사용 가능한 TTS/STT로 `python "$S/narrate.py" "$P/script.json" --stt` 후 타임라인을 생성한다. 필수 STT가 불가능하면 blocked다. VO가 없으면 `lines: []`로 narrate만 생략하고 화면 카피 검토는 한다. 음성 없는 최종본의 STT 적용 조건은 `delivery-contract.md`와 도구 도움말에 따른다. 게이트는 scene 실행과 실제 사람의 이름·승인·구체적 결론을 요구한다. 사용자에게 창작 결정을 떠넘기지 않되 실제 사람의 납품 검토가 아직 없다면 승인으로 꾸미지 않고 blocked로 남긴다. `--init`으로 기존 파일을 덮어쓰지 않는 초안을 만들 수 있다. manifest는 실제 증거로 작성하고 `references/delivery-contract.md`와 `--help`의 현재 스키마를 따른다. 게이트 실패·미설치·검증 불가는 blocked이며 통과로 보고하지 않는다. 자동 검사는 시각적 판단이나 청취를 대체하지 않는다.

이미지는 제공된 네이티브 이미지 보기 도구로 원본·시트·띠를 실제 열어 눈으로 판정한다. 도구가 없으면 사용 가능한 로컬 이미지 뷰어를 이용하고 볼 수 없다면 blocked로 기록한다. 음성은 실제로 들을 수 있는 도구가 없는 한 수치와 STT로만 검증했다고 밝히고 사용자 청취를 요청한다.

## 0. 환경 점검

```bash
python3 "$S/preflight.py"
```

결과의 "쓸 수 있는 경로"를 콘셉트에 반영한다.

- **도구가 없을 때**: 자동 설치나 네트워크 접근을 하지 않는다. 선택적 이미지 기능은 코드 그래픽·허가된 사용자 사진으로 대체한다. 필수 독립 역할·시각 검토가 불가능하면 blocked로 기록한다.
- **나레이션 또는 STT 경로가 없을 때**: 요청된 나레이션과 필수 검증을 임의로 제거하지 않는다. 로컬 도구를 먼저 확인하고 불가능하면 해당 산출물·검증을 blocked로 보고한다. 음악은 합성 경로로 만든다.
- **고른 보이스가 막힐 때**(Free 플랜은 라이브러리 보이스를 쓸 수 없다): `python3 $S/eleven.py voices --lang ko`로 쓸 수 있는 보이스를 고르거나 플랜 업그레이드를 안내한다.

## 1. 다섯 사용자 결정

[five-decisions.md](five-decisions.md)를 읽고 질문한다. 실제 답변이 없거나 불완전하면 대기한다. 승인 전에는 2단계로 넘어가지 않는다. 사용자에게 팔레트·연출·서체 등 불필요한 추가 승인까지 요구하지 않는다.

## 2. 콘셉트

`references/brief.md`의 "콘셉트 만들기"를 읽는다. 콘셉트가 약하면 뒤 단계에서 아무리 다듬어도 템플릿 영상과 구분되지 않으므로, 이 단계에 시간을 쓴다.

- 서로 다른 방향의 후보를 3개 이상 쓴다. 후보마다 한 문장 아이디어, 첫 5초의 화면, 구간 구성, 한글을 쓰는 방식, 이 영상에서 새로 풀어야 할 기술 과제를 적는다.
- 후보를 같은 기준으로 비교해 고른다: 첫 5초만 보고도 기억에 남는가, 앞 구간을 본 사람이 다음 구간을 예상하지 못하는가, 표현 범위가 넓은가, 이 주제가 아니면 성립하지 않는가, 템플릿 영상과 구분되는가, 한글의 형태를 재료로 쓰는가, 엔진과 남은 시간으로 만들 수 있는가.
- 고른 콘셉트를 `<프로젝트>/concept.md`에 쓴다. 구간마다 아트 디렉션(매체·팔레트·서체·움직임의 성격·질감)을 따로 정한다. 정하는 방법은 `references/design.md`의 "아트 디렉션 정하기"에 있다.
- 쇼릴(작업 모음·자기 소개)의 구성 방법은 `references/story.md`의 "쇼릴"에 있다.
- 비교한 세 가지 이상 후보, 점수, 오프닝과 선택 근거를 `production-plan.json`에 남긴다. 점수의 기계적 순위보다 이 영상에서 중요한 절충의 이유를 적는다. 콘셉트를 정하면 사용자에게 한두 줄로 알리고 확인을 기다리지 않고 진행한다.

## 3. 조사와 자료

먼저 프로젝트를 만든다. 폴더 구조, 엔진, 한글 폰트, 렌더러 의존성이 한 번에 준비된다.

```bash
python3 "$S/new_project.py" <프로젝트> --offline --ratio 16:9 --duration 60
```

기본 서체 세트 밖의 Google Fonts 한글 서체는 `--fonts`로 더한다(여러 번 쓸 수 있고, 다시 실행해도 유지된다).

`reel/scenes.js`는 빈 장면 파일로 생긴다. API 사용 예시는 `reel/_example_scenes.js`에 있다. 예시의 화면을 출발점으로 삼지 말고 콘셉트에서 새로 쓴다.

인물·기업·행사·제품이 주제면 독립 research 역할에 조사를 맡긴다. 프롬프트는 `references/brief.md`의 "조사 요청 프롬프트"에 있다.

- 결과는 `research/research.md`에 남긴다. 사실마다 출처 URL과 확실도(확인/단일 출처/미확인)를 적는다.
- 영상에 넣는 숫자와 사실은 출처가 있는 것만 쓴다. 사용자가 준 정보가 조사 결과와 다르면 조사 결과를 따르고, 납품 보고의 "요청과 다르게 반영한 것"에 적는다.
- 실제 사진은 사용자 제공 자료, 공식 사이트, 보도 사진에서 고르고 출처를 `research/photos.md`에 적는다. 보도 사진은 납품 보고에 "공개 전 사용 허락 확인 필요"로 표시한다.
- 브랜드 색은 공식 사이트 CSS나 로고에서 뽑는다. 로고는 그 회사의 영상일 때만 공식 파일을 쓰고, 다른 회사 로고는 그리지 않는다.

## 4. 구성과 원고

`references/story.md`를 읽는다. 쇼릴 구성, 용도별 참고 구성, 길이별 기준값, 카피 규칙, 발음 표기 규칙이 있다.

- [creative-score.md](creative-score.md)에 따라 `<프로젝트>/creative-score.json`을 먼저 작성한다. 사용자 승인 범위 안에서 캐스팅 경로를 확정하고 `script.json`의 각 장면 ID에 매체·질감·매치 컷·소리 조합과 목표 큐를 붙인다. 제작자는 5단계의 실제 타임라인에 계획을 맞추고, 10단계의 최종본에서 관측 시간·증거·실현 원고를 채운다. 계획값을 실측값으로 복사하지 않는다.
- `storyboard.md`: 구간·장면 표(시간·화면 카피·나레이션·화면 설계·전환·효과음·출처)
- `script.json`: 나레이션 줄, 장면 경계, 효과음, 음악. 형식은 `narrate.py` 맨 위 설명과 `story.md`의 "script.json 쓰는 법"을 따른다.
  - 구간·장면 경계는 `scenes`에 적는다. 시작·끝에 마디 큐(`bar9`)와 히트 큐(`music.hit2`)를 쓸 수 있다.
  - 나레이션이 없으면 `"lines": []`로 두고 `scenes`·`sfx`·`music`만 채운다. `narrate.py`는 건너뛰고 `timeline.py`부터 실행한다.
  - 나레이션이 있으면 화면 표기(`text`)와 발음 표기(`tts`)를 나눠 쓰고, 장면 전환과 맞출 단어에 `cues`로 이름을 붙인다. 분량은 60초에 발음 표기 기준 255자(공백 제외)를 넘기지 않는다. 넘치면 화면이 나레이션을 따라가지 못한다.
- 날짜가 나오면 요일을 달력으로 대조한다(`python3 -c "import datetime;print(datetime.date(2026,11,20).strftime('%A'))"`). 맞지 않으면 요일을 빼고 보고에 적는다.

카피 검토는 VO 유무와 무관하게 `story.md`의 독립 copy-review 계약으로 반드시 수행하고 수용·기각을 기록한다.

## 5. 오디오를 먼저 만든다

화면의 시각은 음악 박·히트와 나레이션 단어에서 정해지므로 오디오를 먼저 확정한다. 쇼릴은 음악이 편집의 기준이다. 음악 스펙의 섹션을 `concept.md`의 구간과 맞추고, 곡의 장르·악기·질감은 `global_styles`로 콘셉트에 맞게 적는다. 자세한 기준은 `references/audio.md`에 있다.

아래 ElevenLabs 명령은 명시적으로 승인된 유료 접근이 필요할 때만 실행한다. 기본 음악은 합성 경로다.

```bash
python3 $S/narrate.py <프로젝트>/script.json --stt            # 나레이션이 있을 때. ✗ 줄은 고쳐서 다시
python3 $S/music_tools.py plan <프로젝트>/audio/music/spec.json # 음악 스펙 → ElevenLabs 구성 플랜
python3 $S/eleven.py music <프로젝트>/audio/music/music.mp3 --plan <프로젝트>/audio/music/plan.json
#   402(유료 플랜 필요)면: python3 $S/synth_music.py music <프로젝트>/audio/music/spec.json <프로젝트>/audio/music/music.wav
python3 $S/music_tools.py analyze <프로젝트>/audio/music/music.mp3   # 템포·히트 → 구간 경계를 히트에 맞춘다
python3 $S/eleven.py sfx-kit <프로젝트>/audio/sfx --names impact,riser   # 범용 프리셋이 필요한 곳만(합성: synth_music.py sfx). 구간 재질에 맞는 소리는 eleven.py sfx "prompt"
python3 $S/timeline.py <프로젝트>/script.json --music-analysis audio/music/analysis.json
```

- 음악 섹션은 4마디 단위로 잡는다(120 BPM이면 8초). ElevenLabs Music은 그 단위로 곡을 만들기 때문에, 드롭이 원하는 시각보다 늦게 나오면 `music_tools.py splice`로 빌드업 끝 몇 박 뒤에 드롭 구간을 이어 붙여 당긴다.
- 효과음은 화면의 움직임마다 맞춰 설계한다. 프리셋 이름만 고르지 말고 `eleven.py sfx "prompt"`로 구간의 재질(종이, 유리, 액체, 전자음)에 맞는 소리를 만든다.

`timeline.py`가 `timeline.json`(믹서·검수용)과 `reel/timeline.js`(화면용 큐·단어 시각·소리 크기 곡선)를 만든다. 겹침·길이 초과·큐 누락이 있으면 ✗로 알려 주므로 모두 고친 뒤 장면을 만든다. 나레이션 문구나 시각을 바꿀 때는 `script.json`만 고치고 `narrate.py`(바뀐 줄만 다시 생성)와 `timeline.py`를 다시 실행한다.

## 6. 이미지

콘셉트에 사진이나 생성 이미지가 필요할 때만 한다. `references/images.md`를 읽는다.

- 생성: 사용 가능한 네이티브 이미지 도구 또는 실제 발견한 선택적 도우미를 쓴다. `images.md`의 검색·오프라인 계약을 따른다.
- 사람이 나오는 사진풍 이미지: `photoreal` 스킬로 프롬프트를 만든다.
- 실제 대상을 닮게 만들 때: 네이티브 참조 이미지 지원 도구가 있으면 사진을 붙인다. `$S/codex_ref_image.sh`는 Bash와 해당 Codex CLI의 이미지 지원이 실제 가능할 때만 쓴다.
- 후처리: `python3 $S/prep_images.py <프로젝트>/assets/gen --out <프로젝트>/assets/img [--cutout]`. 레터박스 제거, 확대, 누끼를 한다.
- 확인: `python3 $S/prep_images.py --sheet <프로젝트>/assets/img --out <프로젝트>/qa/sheet_images.png`로 시트를 만들어 네이티브 이미지 보기 도구로 본다. 손가락·글자·로고가 섞인 이미지는 다시 만든다.

## 7. 스타일 프레임

전체 장면을 쓰기 전에 구간마다 대표 프레임을 1~2장 만들어 한 시트로 본다.

- 각 프레임을 포스터로 써도 될 수준인가, 구간끼리 서로 다른 작업으로 보이는가, `design.md`의 "뻔한 화면"에 해당하는 요소가 이유 없이 들어가 있지 않은가를 본다.
- 기준에 못 미치는 구간은 이 단계에서 방향을 바꾼다. 방향이 둘 이상 떠오르는 구간은 둘 다 만들어 비교한다. 장면을 다 만든 뒤에 방향을 바꾸는 것보다 비용이 적다.
- 실제 본 프레임의 경로와 승인자·이유를 각 `production-plan.json` shot에 기록한다. [제작 계획 계약](production-lock.md)의 shot ID, 역할, 매체·팔레트·서체·움직임, 중요 순간·큐, 선택 이유를 채우고 `python3 "$S/production_gate.py" validate-plan "$P"`를 검증한다. 유효한 스타일과 플랜을 각 scene 역할 TaskFile에 넣고 서로 다른 장면 파일로 병렬 작업한다(한 구간은 단일 역할).

## 8. 장면 제작

`references/engine.md`(엔진 API, 장면 작성법, WebGL·3D, 나눠 만들기)와 `references/design.md`(아트 디렉션, 움직임 원칙, 리듬, 한글 타이포)를 읽고 장면을 쓴다. `references/techniques.md`는 검증된 기법 코드 22종이다. 콘셉트가 요구하는 표현이 거기 있으면 코드를 가져다 쓰고, 없으면 새로 만든다. 목록에서 고르는 것으로 장면을 기획하지 않는다.

- 엔진 규칙: 화면은 시간 t의 순수 함수다. `Math.random`, `Date.now`, CSS transition·animation, 이전 프레임 상태에 기대는 코드를 쓰지 않는다. 렌더러가 임의 시각으로 이동하고 여러 워커가 나눠 그리기 때문이다. 물리 시뮬레이션처럼 누적이 필요한 계산은 setup에서 고정 간격으로 미리 계산해 두고 render에서 시각으로 읽는다.
- 표현 수단에 제한을 두지 않는다. DOM·SVG, 캔버스 2D, WebGL2 셰이더, three.js 3D가 모두 렌더된다(`engine.md`의 "WebGL: 셰이더와 3D").
- 시각은 숫자를 직접 쓰지 말고 `REEL.cue('이름')`로 타임라인 큐를 쓴다. 그래야 오디오를 다시 만들어도 화면이 따라온다.
- 하드 컷·상태 전환은 큐보다 0.5프레임 앞에 둔다(`cue(x) - 0.5/fps`). 모션 블러 셔터가 프레임 앞뒤에 걸쳐 있어서, 그래야 큐 프레임에 새 상태가 정확히 보인다. 장면 경계도 같다: `REEL.scene({ start: cue('scene.s02') - 0.5 / REEL.fps, end: cue('scene.s02.end') - 0.5 / REEL.fps, … })`. 정수 초 큐를 그대로 쓰면 `--sub 4` 렌더에서 경계 프레임에 앞뒤 구간이 섞인다.
- 첫 프레임을 어떻게 시작할지는 콘셉트가 정한다. 빈 화면·정적·페이드로 시작한다면 의도를 `concept.md`에 적는다. 의도하지 않은 빈 프레임으로 시작하지 않는다.
- 색은 `concept.md`의 구간별 아트 디렉션을 따른다. 실존 브랜드가 주제면 공식 색(사이트 CSS·로고)을 쓴다. `reel/index.html`의 색 토큰은 회색 자리 표시 값이므로 그대로 두지 않는다.
- 3분 넘는 영상이나 구간이 많은 쇼릴은 구간마다 `scenes_sNN.js`로 나누고 독립 scene 역할에 나눠 맡길 수 있다(`engine.md`의 "나눠 만들기").

## 9. 초안 렌더와 비평 반복

통합된 장면·오디오·자산을 검토 라운드마다 먼저 `python3 "$S/production_gate.py" snapshot "$P"`으로 고정한다. 이후 전체 시트·컷 시트·`qa/strip_<timeline-ID>.png`를 구간마다 새로 만들고 여덟 질문으로 실제 독립 검토를 받는다. 소스나 자산을 고치면 새 스냅샷 → 새 시트·띠 → 새 리뷰가 필요하다. [실제 사용 예시](production-lock.md)를 따른다.

```bash
node $S/render.mjs --dir <프로젝트>/reel --stills <시작+0.5>,<큐+0.4>,<끝-0.6> --outdir <프로젝트>/qa/stills_<장면>   # 장면 하나를 만들 때마다
node $S/render.mjs --dir <프로젝트>/reel --every 0.5 --outdir <프로젝트>/qa/stills     # 전체 스틸(모든 장면이 생긴 뒤)
python3 $S/contact_sheet.py --dir <프로젝트>/qa/stills --out <프로젝트>/qa/sheet_stills.png --timeline <프로젝트>/timeline.json
node $S/render.mjs --dir <프로젝트>/reel --out <프로젝트>/out/draft.mp4 --scale 0.5 --fresh  # 초안(60초에 약 30초)
python3 $S/contact_sheet.py --video <프로젝트>/out/draft.mp4 --every 1 --out <프로젝트>/qa/sheet_draft.png
python3 $S/motion_check.py <프로젝트>/out/draft.mp4 --timeline <프로젝트>/timeline.json   # 실수로 멈춘 구간·큰 움직임 부족·섬광 과다를 시각과 장면 이름으로 알려 준다
python3 $S/contact_sheet.py --video <프로젝트>/out/draft.mp4 --around <구간 경계 초들> --frames 3 --out <프로젝트>/qa/sheet_cuts.png
```

만든 시트는 **반드시 네이티브 이미지 보기 도구로 열어 직접 본다.** 렌더한 프레임을 보지 않고 완료라고 하지 않는다.

초안마다 `references/qa.md`의 "비평"을 따라 구간별로 유지·고침·다시 만듦을 판정하고 `qa/critique_NN.md`에 남긴다. 실제 전체 시트와 각 구간 프레임 띠를 독립 검토에 전달한다. 가장 약한 구간은 수치를 조정하기보다 방향을 바꿔 다시 만든다. 한 번 고치고 끝내지 않는다. 모든 구간이 "유지"가 되고 `qa.md`의 기술 점검표를 통과할 때까지 반복한다. 최종 렌더 전에 한 번은 새 독립 blind-critique 역할에 실제 시트·프레임 띠 이미지와 여덟 질문만 주고 판정을 받아 `qa/critique_NN.md`에 남긴다. 만든 쪽이 놓친 문제를 찾기 위해서다.

`motion_check.py`가 △를 내면 그 시각이 의도한 정지인지 확인하고, 아니면 사건을 더한다. 섬광 ✗는 의도와 관계없이 초안 단계에서 고친다(광과민성). 최종 렌더 뒤에 고치면 렌더를 다시 해야 한다. 초안(모션 블러 없음)에서 통과해도 최종 렌더(`--sub 4`)에서는 컷이 두 프레임에 섞여 섬광이 늘 수 있다. 밝은 바탕에서 컷이 잦은 구간은 최종 렌더 전에 그 구간만 `render.mjs --from <초> --to <초> --sub 4 --scale 0.5 --out <프로젝트>/out/chk_<구간>.mp4`로 뽑아 `motion_check.py`로 확인한다. 렌더러가 종료 코드 2로 끝나면 페이지 오류가 난 것이니 로그의 오류부터 고친다.

중립 TaskFile에 `timeline.json`의 모든 `scenes[].id`와 시간 범위를 포함한다. 매 라운드 원본·사이드카·이미지를 보존한다. 마지막 독립 판정에 FIX/REBUILD가 남으면 수정하고 새 이미지로 다시 받거나 검토용 시안으로 종료한다. 제작자 수용, 예산 소진, 이전 KEEP는 종결 증거가 아니다.

## 10. 최종 렌더·믹스·마감

```bash
# 마지막 리뷰의 실제 원본 파일명으로 교체. 한 명령이라도 실패하면 이 단계에서 중단한다.
python3 "$S/production_gate.py" seal "$P" --review qa/round_01/blind.md &&
python3 "$S/production_gate.py" render "$P" &&
python3 "$S/mix.py" "$P/timeline.json" &&
python3 "$S/finish.py" --video "$P/out/video.mp4" --audio "$P/audio/mix.wav" \
  --name "<제목>_<길이>s" --outdir "$P/out" --timeline "$P/timeline.json"
```

나레이션에 리버브를 넣지 않는다. 2.4초 홀을 `--hall 0.12`로 걸었던 영상에서 "나레이션에 에코가 너무 많다"는 지적을 받았다. 공간감이 꼭 필요할 때만 `--hall 0.04~0.08`을 쓰고, `mix.py`가 출력하는 "말 끝 잔향"이 ✓(-32dB 이하)인지 확인한다.

`mix.py`가 줄마다 "나레이션 대 배경" dB를 보여 준다. ✗(6dB 미만)인 줄은 근처 효과음을 줄이거나 핵심 단어에서 0.2~0.3초 비켜 놓고 다시 믹스한다. 원본 오디오·타임라인·장면 입력을 바꾸지 않는 믹스 설정만 고칠 때는 `mix.py`와 `finish.py`만 다시 돌린다. 원본 입력이 달라지면 잠금부터 다시 한다.

## 11. 자동 검수와 납품 보고

```bash
python3 $S/qa_check.py <프로젝트>/out/<이름>.mp4 --timeline <프로젝트>/timeline.json --script <프로젝트>/script.json --stt
```

규격, 음량, 너무 어두운 구간, 섬광, 멈춘 화면, 완성 믹스의 받아쓰기(숫자 오인식 포함)를 검사하고 `qa/qa_report.md`와 최종 시트를 만든다. "고칠 것"을 모두 처리하고 최종 시트를 네이티브 이미지 보기 도구로 본 뒤 납품한다. STT에서 한 번만 틀린 줄은 한 번 더 돌려 두 번 다 틀릴 때 고친다.

최종 프레임·오디오와 `creative-score.json`의 큐를 구간별 대조해 싱크 증거와 실제 재생 순서의 원고를 완성한다. 시각이 바뀌었으면 최종본 시트·띠로 다시 독립 비평을 받는다. `delivery.json.creative_score`에 경로를 넣고 게이트를 실행한다. 오류·과거 형식·검토용 상태를 결과에서 생략하지 않는다.

납품 보고와 `제작노트.md` 형식은 `references/qa.md`의 "납품"에 있다. 다음을 반드시 넣는다.

- 산출물의 **절대 경로 표**
- 구간 구성표와 고른 콘셉트, 버린 후보
- Codex가 정한 것(무드·길이·나레이션 여부 등)과 요청과 다르게 반영한 것
- 공개 전 확인할 것: 사진 사용 허락, 단일 출처 사실, 시점이 지나면 틀리는 정보, AI 생성 인물이 가상이라는 점
- 재생성 명령
- 사운드를 직접 들어 봐 달라는 요청. Codex는 소리를 들을 수 없고 수치로만 확인했다.

## 권리와 사용 허락

사진·로고·음악·폰트·생성물 각각 출처, 저작권자, 라이선스와 영상 제작·편집·배포·상업적 사용 범위, 표기 의무 및 확인 시점을 기록한다. 공개된 파일이나 보도 사진이라는 이유만으로 사용 허락을 추정하지 않는다. 허락이 불명확하면 공개 전 확인 필요로 남기고 공개 가능한 대체물을 찾는다.

## 지킬 것

- 실존 인물의 얼굴·몸은 이미지로 생성하지 않는다. 생성 이미지는 얼굴이 보이지 않는 환경·사물·뒷모습 컷으로 쓴다.
- 실존 회사의 로고·브랜드를 흉내 내지 않는다. 가상 의뢰 구간의 브랜드는 이름과 표장을 새로 만든다.
- 영상의 숫자·직함·연도는 조사 출처가 있는 것만 쓴다. 연출용 가상 수치를 쓰면 화면이나 보고에 그렇다고 밝힌다.
- 음악 프롬프트에 아티스트·작곡가·곡 이름을 넣지 않는다. 저작권 필터에 걸려 400으로 거부된다.
- ElevenLabs 크레딧을 아낀다. 바뀐 줄만 다시 만들고, `takes`는 고유명사·숫자 줄에만 쓴다.
- 섬광은 어두운 배경에서 opacity 0.15 이하로 쓰고, 1초에 3번을 넘기지 않는다(광과민성).

## 자주 생기는 문제

| 증상 | 조치 |
| --- | --- |
| 구간들이 서로 비슷해 보임 | 이웃한 구간끼리 매체·팔레트·서체·움직임·질감 가운데 두 가지 이상이 다른지 확인한다. 아니면 약한 쪽 구간의 아트 디렉션을 다시 정한다 |
| 영상이 멈춰 보이거나 밋밋함 | `motion_check.py`가 알려 준 시각이 의도한 정지인지 확인한다. 아니면 새 사건(등장·재배치·카메라 이동)을 넣고, 전경·배경을 다른 속도로 움직이고, 퇴장을 다음 구도로 이어지는 움직임으로 바꾼다 |
| 나레이션이 목표 길이를 넘김 | 원고를 줄인다(60초 = 255자 이하, 짧은 줄이 많으면 더 적게). 그래도 넘치면 speed 1.05까지만 올린다 |
| 이름·숫자를 잘못 읽음(이훈희→이후니, 2026→2025) | 발음 표기 수정 → 쉼표로 끊기("이공, 이육") → `takes` 3~5 → 모델 `eleven_v3`로 그 줄만 교체 |
| 나레이션에 에코·울림이 많음 | `--hall` 없이 `mix.py`와 `finish.py`만 다시 돌린다(영상 재렌더 불필요). 리버브를 남길 때는 `mix.py`의 "말 끝 잔향"이 ✓일 때까지 `--hall`을 낮춘다 |
| 완성 믹스에서 말이 묻힘 | 타격음을 핵심 단어에서 0.2~0.3초 비키기, 해당 줄 `gain_db` +2~3, `--duck` 0.8 |
| 오류 JSON이 mp3로 저장됨 | `eleven.py`가 막는다. 직접 curl을 쓰지 말고 스크립트를 쓴다 |
| Python에서 ElevenLabs 호출 시 SSL 오류 | 검증을 끄지 않는다. `eleven.py`는 curl을 쓰므로 이 문제가 없다 |
| 화면 글꼴이 기본 고딕으로 나옴 | 렌더 로그의 "폰트" 줄 확인, `reel/fonts/fonts.css`에 그 굵기가 있는지 확인 |
| WebGL 화면이 검게 나옴 | 컨텍스트를 `preserveDrawingBuffer: true`로 만들었는지, render 안에서 그리는지 확인한다. 라이브러리는 `reel/lib/`에 파일로 두고 불러온다 |
| 장면 경계에서 빈 화면·잔상 | `contact_sheet.py --around`로 ±3프레임을 보고 퇴장을 컷 0.1초 전에 끝낸다 |
| 음악이 플랜의 섹션 길이와 다름 | 정상이다(대개 4마디 단위로 생성됨). `music_tools.py analyze`로 히트를 읽고 구간 경계를 히트에 맞추거나, `splice`로 드롭을 원하는 시각에 옮긴다 |
| 세로(9:16) 영상의 HUD·자막이 앱 UI에 가림 | `fx.js`가 세로 영상이면 위 250px·아래 420px을 자동으로 피한다. 직접 그린 요소도 이 영역을 비운다 |
| 영상이 yuvj420p·풀레인지로 나옴 | `render.mjs`와 `finish.py`를 거치면 yuv420p·tv로 나온다. 다른 도구로 인코딩하지 않는다 |

## 참조

| 파일 | 언제 읽나 |
| --- | --- |
| `references/brief.md` | 1·2단계: 물을 것과 묻지 않을 것, 콘셉트 만들기와 `concept.md` 양식, 시간·크레딧 추정, 조사·사진 수집 프롬프트 |
| `references/story.md` | 4단계: 쇼릴 구성, 용도별 참고 구성, 길이별 기준값, 카피·발음 표기 규칙, 원고 양식 |
| `references/audio.md` | 5·10단계: 보이스·모델·설정, ElevenLabs 키·플랜, 음악·효과음, 믹스 기준 |
| `references/images.md` | 6단계: 이미지 생성·실사 사진·누끼·후처리 |
| `references/design.md` | 2·7·8단계: 아트 디렉션 정하기, 뻔한 화면, 움직임 원칙, 리듬, 한글 타이포, 안전 영역, 전환 |
| `references/engine.md` | 8단계: 엔진 API, 장면 작성법, WebGL·3D, 나눠 만들기 |
| `references/techniques.md` | 8단계: 검증된 기법 코드 22종과 싱크·첫 프레임·섬광·결정성 규칙 |
| `references/qa.md` | 9·11단계: 비평, 기술 점검표, 시트 읽는 법, 납품 보고·제작노트 양식 |
