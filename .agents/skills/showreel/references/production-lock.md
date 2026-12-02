# 제작 계획과 초안 잠금

`production_gate.py`가 풀 해상도 최종 영상의 실행 진입점이다. `render.mjs` 직접 호출은 스타일 프레임, 띠, 저해상도 초안, 짧은 구간 실험용이다. 잠금은 **시각 최종 렌더의 실행 조건**이며 납품 승인이나 사람의 판단을 대체하지 않는다. 최종 믹스·마감·QA·사람의 승인·`delivery_gate.py`는 그대로 필요하다.

## `production-plan.json` v1

아래는 4초 예시의 한 장면이다. 예시는 입력 구조만 보여 주며, 실제 검토의 증거나 승인 영수증이 아니다. 실제 프로젝트의 모든 `timeline.json.scenes[].id`에 대응하는 shot을 작성하고 `timeline.py`가 만든 큐를 적는다. 개별 shot이 영상에서 맡는 역할과 다음 컷에 영향을 주는 선택을 설명한다. 브랜드 영상의 일관성처럼 콘셉트에 맞는 사유를 쓰며, 22개 기법을 하나씩 채우거나 항목별 고정 배점을 사용하지 않는다.

```json
{
  "version": 1,
  "concepts": [
    {"id":"press","premise":"인쇄 압력으로 문제를 시각화한다","opening":"한글 획이 종이에 눌린다","score":8,"rationale":"압력과 메시지가 같은 순간에 읽힌다"},
    {"id":"glass","premise":"겹친 유리로 정보의 양을 보여준다","opening":"반사면에 제목이 숨었다 나타난다","score":7,"rationale":"시각적 깊이는 있지만 작은 화면에서 첫 카피가 늦게 읽힌다"},
    {"id":"grid","premise":"빈 칸에 자모를 조립한다","opening":"자모가 틀을 두드린다","score":7,"rationale":"리듬은 명확하지만 주제와 직접 연결되는 동작이 부족하다"}
  ],
  "chosen":"press",
  "choice_rationale":"첫 타격에서 메시지가 읽히는 쪽을 택하고 반사 표현은 덜어낸다.",
  "audio":{"mode":"audio_first","anchor":"audio/music/music.wav","rationale":"첫 다운비트 뒤 두 번째 타격음이 활자의 눌림을 결정한다."},
  "shots":[{
    "id":"s01","role":"전체 영상의 갈등을 즉시 보여주는 오프닝",
    "medium":"SVG 활자와 스캔한 종이","palette":"먹과 미색, 새빨간 이음선","type":"굵은 고딕의 네모꼴과 받침 분리",
    "motion":"미리 움츠린 뒤 2프레임 압착, 종이의 잔진동",
    "cue":"music.hit2","critical_moment":"타격에 맞춰 마지막 받침이 종이 홈에 찍히는 순간",
    "rationale":"모든 획을 함께 흔들면 읽기 어려워서 받침만 움직인다.",
    "style":{"verdict":"APPROVED","reviewer":"실제로 프레임을 본 검토자 이름으로 교체","rationale":"작은 화면에서도 받침의 윤곽이 사라지지 않는다.","frames":["qa/style_s01.png"]}
  }]
}
```

`audio_first`는 실제 음악·VO·효과음 파일 중 하나를 `anchor`로 지정한다. 무음은 실제 오디오 없는 타임라인에서만 `{"mode":"silent","rationale":"…"}`를 쓴다. 무VO는 무음이 아니다. 장면 ID에는 영문자·숫자·`_`·`-`를 쓴다. `cue`는 장면 안의 실제 이름이며, 장면 등록 시 경계도 다음처럼 실제 이름을 사용한다. 고정 숫자는 디자인 오프셋에만 사용한다. 바뀐 오디오·씬 경계는 `script.json`과 `timeline.py`에서 바로잡는다.

```js
const { cue } = REEL;
const halfFrame = .5 / REEL.fps;
const impactAt = cue('music.hit2');
REEL.scene({ id: 's01', start: cue('scene.s01') - halfFrame,
  end: cue('scene.s01.end'), render(t, { t: globalTime }) { /* animate using globalTime - impactAt */ } });
```

마지막 장면 끝은 전체 길이와 동일하게 유지한다. 내부 하드컷은 서로 맞는 반 프레임 오프셋을 쓴다. 계약은 cue 호출과 장면 타이밍을 브라우저에서 확인하지만 장면의 모든 연출 계산이 그 큐로부터 파생되었는지 또는 실제 싱크가 좋았는지는 보장하지 않는다. 띠의 시각 판단과 완성 믹스의 싱크 확인을 생략하지 않는다.

## 실제 실행 순서 (PowerShell 7)

`$S`는 이 스킬의 `scripts` 절대 경로, `$P`는 실제 새 프로젝트 경로다. 예시 띠 시간은 `s01`의 실제 중요 순간에 맞추어 바꾸고 모든 장면에 반복한다. 띠 원본 폴더를 라운드마다 새로 만든다. 이전 리뷰에 첨부된 이미지가 다시 쓰이지 않도록 **새 리뷰 라운드 전에 그 원본·사이드카·첨부 바이트와 경로를 보존**해야 한다. 라운드별 증거는 `qa/round_NN/`에 만들고 `--review qa/round_NN/blind.md`를 쓴다.

```powershell
$R = "$P/qa/round_01" # 다른 번호/경로 사용, 끝난 라운드는 덮지 않음
New-Item -ItemType Directory -Force $R | Out-Null
python "$S/timeline.py" "$P/script.json" --music-analysis audio/music/analysis.json
if ($LASTEXITCODE -ne 0) { throw 'Timeline blocked' }
# 스타일 승인과 production-plan.json 작성 직후, 역할에 작업을 넘기기 전에:
python "$S/production_gate.py" validate-plan "$P"
if ($LASTEXITCODE -ne 0) { throw 'Plan blocked' }
# 역할의 장면 코드 통합 완료 직후, 새 리뷰에 쓸 프레임을 뽑기 전에:
python "$S/production_gate.py" snapshot "$P"
if ($LASTEXITCODE -ne 0) { throw 'Draft snapshot blocked' }
node "$S/render.mjs" --dir "$P/reel" --scale 0.5 --fresh --out "$P/out/draft.mp4"
if ($LASTEXITCODE -ne 0) { throw 'Draft blocked' }
python "$S/contact_sheet.py" --video "$P/out/draft.mp4" --every 0.25 --out "$R/sheet_draft.png"
python "$S/contact_sheet.py" --video "$P/out/draft.mp4" --around 1.75 --frames 3 --out "$R/sheet_cuts.png"
node "$S/render.mjs" --dir "$P/reel" --scale 0.5 --every 0.033 --from 1.5 --to 2 --outdir "$R/stills_s01"
python "$S/contact_sheet.py" --dir "$R/stills_s01" --out "$R/strip_s01.png"
python "$S/motion_check.py" "$P/out/draft.mp4" --timeline "$P/timeline.json"
# 실제 시트와 띠를 함께 열어 확인한다. 아래 neutral_task.md에는 실제 ID·시간 범위만 넣는다.
& "$S/codex-role.ps1" -Role blind-critique -Project "$P" -TaskFile "$R/neutral_task.md" -OutFile "$R/blind.md" -Images @("$R/sheet_draft.png", "$R/sheet_cuts.png", "$R/strip_s01.png")
if ($LASTEXITCODE -ne 0) { throw 'Independent review blocked' }
python "$S/production_gate.py" seal "$P" --review qa/round_01/blind.md
if ($LASTEXITCODE -ne 0) { throw 'Draft lock blocked' }
python "$S/production_gate.py" render "$P" --workers 2
if ($LASTEXITCODE -ne 0) { throw 'Final render blocked' }
```

스크립트 버전 1은 리뷰 원본과 같은 디렉터리에서 `sheet_draft.png`, `sheet_cuts.png`, `strip_<ID>.png`를 찾아야 한다. 표를 다시 쓴 문서가 아니라 실제 `codex-role.ps1`의 원본과 `.run.json`이 필요하다. 셋 모두 역할의 실제 이미지 인자여야 하고 장면마다 `KEEP`가 있어야 한다. 검토 불가, 새 라운드에 `FIX`/`REBUILD`, 또는 이미지가 누락되면 `BLOCKED`이다. 파일을 조작하거나 영수증을 직접 작성하지 않는다.

스냅샷은 프로젝트의 로컬 입력(예: `reel/`, `assets/`, 원본 오디오, 프로젝트 CSS·폰트·타임라인)과 승인 프레임을 해시하고, `qa/`, `out/`, 도구 디렉터리, 최종 믹스는 자동 수집에서 제외한다. 의도적으로 제외 디렉터리에서 참조하는 입력은 선택적 `"dependencies":["qa/approved-texture.png"]`로 명시한다. 루트 외 로컬 파일·URL은 프로젝트 안에 복사해 써야 한다. 최종 브라우저가 잠그지 않은 경로를 요청하면 막는다. 입력 변경 시 편집 후 `snapshot`부터 다시 실행하여 새 이미지와 새 독립 리뷰를 받는다. 렌더 중 입력이나 판정이 바뀌면 새 MP4를 폐기한다. 기존 `out/video.mp4`가 남아 있어도 이번 실패를 성공으로 보지 않는다.

`python "$S/production_gate.py" check "$P"`는 렌더 없이 현재 잠금을 진단한다. `render` 성공으로 `out/video.mp4`를 얻은 뒤에만 믹스, 마감, 최종 QA 및 독립 납품 게이트로 진행한다. 잠금은 로컬 재현성을 위한 검사이며 파일 출처 인증, 음악 청취, 눈으로 확인한 스타일/동작 검수 자체를 대체하지 않는다.
