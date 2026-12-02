# SVG 무대: 가림이 답을 바꾸는 컷

한 각도에서만 성립하는 제한된 2.5D 투영이다. 카메라가 물체 뒤까지 돌아가야 하면 면을 지어내지 말고 3D로 제작한다. 아래 종이 탭은 기법을 시험할 **독자 예제**이지 모든 영상에 붙이는 오프닝이 아니다. 참고 영상에서는 시선·타이밍 원리만 배우고 도형, 음악, 텍스처, 로고는 가져오지 않는다.

| 시각 | 화면과 귀에서 달라지는 것 |
| --- | --- |
| 정면, `pose(0)` | 기둥이 표식을 완전히 가린다. 종이를 긁는 소리가 먼저 난다. 무엇이 걸렸나? |
| 전환 | 긁는 간격이 짧아지다 끊긴다. 바닥 선보다 탭, 탭보다 앞 기둥이 더 멀리 밀린다. |
| 3/4, `pose(1)` | 오른쪽 단면이 열리고 그림자가 탭 아래로 따라간다. 멈춤쇠가 닿는 소리에 검사 표식이 보인다. 막힌 것이 아니라 표식이 가려졌다는 답이다. |

왼쪽 위가 주광이다. 작은 화면에선 밝은 종이·갈색 측벽·어두운 기둥 순으로 읽고, 원본 크기에선 긁힌 섬유와 층이 진 단면을 본다. 실제 작업에서는 예제의 기호를 주제에 맞는 **의미 있는 정보**로 교체한다.

## `REEL.cue` 연결

[SVG](../assets/svg-stage/signal-tab.svg)와 [포즈 함수](../assets/svg-stage/signal-tab.js)를 `reel/`에 복사한다. `index.html`에서 `scenes.js` 앞에 `<script src="signal-tab.js"></script>`를 한 번 넣는다. `timeline.js`에는 `stage.open < stage.turn < stage.lock < stage.out` 네 절대 초 큐를 실제 비트·접촉음에 맞춰 준비한다. `setup`은 로컬 SVG를 한 번만 읽고 `render`는 시각만으로 포즈를 재구성한다. `<img>`는 내부 그룹에 접근할 수 없어 사용하지 않는다.

```js
const keys = ['stage.open','stage.turn','stage.lock','stage.out'];
const [open,turn,lock,out] = keys.map(k => {
  if (!Number.isFinite(REEL.TL.cues[k])) throw Error(`Missing cue: ${k}`);
  return REEL.cue(k);
});
if (!(open < turn && turn < lock && lock < out)) throw Error('Invalid stage cue order');
REEL.scene({ id:'signal-tab', start:open, end:out,
  async setup(el) {
    const r = await fetch('./signal-tab.svg');
    if (!r.ok) throw Error(`signal-tab.svg: ${r.status}`);
    const root = new DOMParser().parseFromString(await r.text(), 'image/svg+xml').documentElement;
    if (root.localName !== 'svg') throw Error('Invalid local SVG');
    this.pose = bindSignalTab(el.appendChild(document.importNode(root,true)));
  },
  render(lt) { this.pose((open + lt - turn) / (lock - turn)); }
});
```

신뢰하는 로컬 파일 하나만 인라인한다. 여러 인스턴스라면 `id`, `url(#…)`, 바인딩 접두사를 함께 바꾼다. [정적 검사](../scripts/check_svg_stage.py)는 이 예제 규격의 로컬 참조와 그룹만 검사한다. 보안 보증·미술 심사가 아니다. 스타일 시트에 `turn`과 `lock` 두 프레임을 나란히 남기고, 독립 검토자가 [디자인 비평 기준](design.md)에 따라 실물 크기와 썸네일 및 유음 시안에서 결정한다.
