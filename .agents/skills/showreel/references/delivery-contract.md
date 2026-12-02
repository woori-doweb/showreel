# 납품 증거 계약 v1

프로젝트 디렉터리를 기준으로 모든 증거 경로를 해석한다. 절대 경로도 프로젝트 내부만 허용하며 심볼릭 링크를 해석한 결과가 밖이면 실패한다. 파일은 비어 있으면 안 된다. manifest는 UTF-8 JSON이며 프로젝트 내부에 둔다. 검사기는 실패 시 항목을 stderr에 출력하고 종료 코드 1을 반환한다. 성공은 0이다. `ffprobe`가 PATH에 필요하다.

```sh
python scripts/delivery_gate.py PROJECT --manifest delivery.json --init
python scripts/delivery_gate.py PROJECT --manifest delivery.json
```

`--init`은 기존 파일을 덮어쓰지 않는다. 아래 예시와 같은 작성용 초안을 만든다. 예시 경로·점수·설명을 실제 증거로 교체해야 하며 초안 자체는 통과하지 않는다. `PROJECT`와 스크립트 경로는 실행 환경에 맞춰 지정한다.

- `stages`: brief, concept, source, timeline, production, qa, delivery 각각 `status: done`과 증거 파일.
- `concepts`: 이름이 다른 3개 이상, 0~10 점수와 평가 근거. `sources`: 주장, 출처 식별자, 추적 증거 하나 이상. `timeline`: 오디오 우선 여부 true, 실제 오디오 파일, 이름과 증거.
- `runs`: 각 출력 파일 옆 `<출력>.run.json`을 읽는다. copy-review, scene, blind-critique는 필수이며 entity/event/product에는 research도 필수다. 무나레이션도 copy-review가 필수다. `reviews`에는 두 검토 각각 approved와 실제 결론을 기록한다. 각 실행의 출력 파일과 내용 해시 및 runId는 서로 달라야 한다. blind-critique에는 서로 다른 still sheet와 strip 두 파일을 images로 첨부한다.
- sidecar 형식: `{"role":"blind-critique","runner":"codex exec","exitCode":0,"startedUtc":"2026-01-01T00:00:00Z","finishedUtc":"2026-01-01T00:01:00Z","runId":"unique-run-id","promptSha256":"<64 lowercase hex>","outputSha256":"<output file SHA-256>","images":[{"path":"evidence/stills.jpg","sha256":"<file SHA-256>"},{"path":"evidence/strip.jpg","sha256":"<file SHA-256>"}]}`. sibling helper가 생성한 실제 파일을 사용한다. images는 다른 역할도 배열로 제공한다. 해시는 파일 바이트의 SHA-256 소문자다. sidecar는 서명이 아니므로 출처나 독립성의 암호학적 인증이 아니다.
- `creative_score`: [구간 스코어](creative-score.md)의 JSON 파일. 프로젝트 루트 `timeline.json`의 모든 `scenes`와 1:1 대응해야 한다. 각 행의 매체·질감·매치컷·소리·실현 원고, 유효 큐, 한 프레임 이내의 관측값 및 싱크 증거 파일을 검사한다.
- 최종 판정은 제작자의 `reviews[].status`가 아니라 `runs.blind-critique` 원본의 해시 검증된 마지막 `showreel-verdicts` 블록에서 읽는다. 과거 Markdown 표는 구간 ID 또는 동일 시간 범위로 대조해 legacy라 출력한다. 모든 ID가 정확히 한 번 KEEP여야 한다. 원본이 없거나 더 최근 라운드가 실패·미해결이면 1 (REVIEW_COPY)이다. 이전 FIX/REBUILD는 재작업 기록, 바뀐 이미지와 새 최종 독립 판정이 있어야 닫힌다. 수정 후 `post_fix_review.evidence`는 바로 그 최종 원본이어야 한다.
- `changes`: fix/rebuild가 있으면 true, 완료된 reworks 하나 이상과 완료된 post_fix_review 증거가 필수다. 없으면 false, 빈 배열, null을 사용한다. 실제 변경이 있는데 false로 기입하는 것은 금지한다.
- `qa`: issues와 warnings는 빠짐없이 기록한다. 각각 id, disposition, measurement, reason, evidence가 필요하다. issues는 resolved만 허용한다. warnings는 resolved 또는 근거 있는 accepted가 가능하며 의도된 저동작 홀드도 구간과 측정값, 이유를 기록한다. `mandatory: true`는 resolved만 허용한다. 빈 배열은 해당 항목이 실제로 없다는 선언이다.
- `features`: image_choice, visual_review, reproducibility는 완료 증거가 필수다. narration=true면 stt와 비어 있지 않은 SRT가 필수다. false면 stt와 srt를 null 또는 생략할 수 있다. paid_audio는 사용 여부, 실제 fallback 파일과 이유가 필요하다. 단, 승인된 완전 무음(무VO, master/share에 오디오 스트림 없음)은 `timeline.silent: true`, `timeline.audio: null`, `paid_audio.used: false`, `fallback: null`과 선택 이유로 기록한다. 무음용 가짜 자산을 만들지 않는다.
- `deliverables`: master/share 각각 정확한 폭, 높이, codec 이름, color_range(`tv`/`pc`), 유리수 fps, 프레임 수, 초 단위 duration, audio 존재 여부를 선언한다. ffprobe는 실제 스트림과 프레임 수를 읽고 두 프레임율, 영상 스트림 duration 및 frames/fps를 비교한다(시간 허용차 0.001초). 영상은 각각 하나여야 한다. poster는 항상 필수다.
- `human_review`: 사람의 이름, approved, 구체적 결론 필수. pending, blocked, unsupported 등의 미완료 상태는 통과하지 않는다.

자동 검사는 파일 존재, 선언, 해시 일치와 스트림 수치만 확인한다. 내용의 진실성, 예술적 품질, 검토자의 실제 독립성, 실제 작업 순서, 누락된 이슈가 없다는 사실을 증명하지 않는다. 검토자는 증거 내용을 직접 확인해야 한다. timestamps 순서 검사는 실제 작업 chronology 증명이 아니다.

## 전체 manifest 예시

```json
{
  "version": 1,
  "subject_type": "product",
  "narration": true,
  "stages": {
    "brief": {
      "status": "done",
      "evidence": "evidence/brief.md"
    },
    "concept": {
      "status": "done",
      "evidence": "evidence/concept.md"
    },
    "source": {
      "status": "done",
      "evidence": "evidence/source.md"
    },
    "timeline": {
      "status": "done",
      "evidence": "evidence/timeline.md"
    },
    "production": {
      "status": "done",
      "evidence": "evidence/production.md"
    },
    "qa": {
      "status": "done",
      "evidence": "evidence/qa.md"
    },
    "delivery": {
      "status": "done",
      "evidence": "evidence/delivery.md"
    }
  },
  "concepts": [
    {
      "name": "A",
      "score": 8,
      "rationale": "평가 근거 기록"
    },
    {
      "name": "B",
      "score": 7,
      "rationale": "평가 근거 기록"
    },
    {
      "name": "C",
      "score": 6,
      "rationale": "평가 근거 기록"
    }
  ],
  "sources": [
    {
      "claim": "검증할 주장",
      "source": "https://example.org/source",
      "evidence": "evidence/source.md"
    }
  ],
  "creative_score": "creative-score.json",
  "timeline": {
    "audio_first": true,
    "audio": "assets/music.wav",
    "named_timeline": "Main audio-first",
    "evidence": "evidence/timeline.md"
  },
  "runs": {
    "research": "evidence/research.md",
    "copy-review": "evidence/copy-review.md",
    "scene": "evidence/scene.md",
    "blind-critique": "evidence/blind.md"
  },
  "blind_images": {
    "still_sheet": "evidence/stills.jpg",
    "strip": "evidence/strip.jpg"
  },
  "reviews": [
    {
      "role": "copy-review",
      "conclusion": "승인 근거 기록",
      "status": "approved"
    },
    {
      "role": "blind-critique",
      "conclusion": "독립 검토 근거 기록",
      "status": "approved"
    }
  ],
  "changes": {
    "fix_or_rebuild": false,
    "reworks": [],
    "post_fix_review": null
  },
  "qa": {
    "issues": [],
    "warnings": [
      {
        "id": "motion-1",
        "disposition": "accepted",
        "measurement": "정지 구간 00:02–00:04, 의도된 홀드",
        "reason": "호흡을 위한 연출",
        "evidence": "evidence/qa.md"
      }
    ]
  },
  "features": {
    "stt": {
      "status": "done",
      "evidence": "evidence/stt.md"
    },
    "paid_audio": {
      "used": false,
      "fallback": "assets/music.wav",
      "reason": "무료 라이선스 음원 사용"
    },
    "image_choice": {
      "status": "done",
      "evidence": "evidence/image-choice.md"
    },
    "visual_review": {
      "status": "done",
      "evidence": "evidence/visual-review.md"
    },
    "reproducibility": {
      "status": "done",
      "evidence": "evidence/reproducibility.md"
    }
  },
  "deliverables": {
    "master": {
      "path": "output/master.mp4",
      "width": 1920,
      "height": 1080,
      "codec": "h264",
      "range": "tv",
      "fps": "30/1",
      "frames": 900,
      "duration": 30.0,
      "audio": true
    },
    "share": {
      "path": "output/share.mp4",
      "width": 1920,
      "height": 1080,
      "codec": "h264",
      "range": "tv",
      "fps": "30/1",
      "frames": 900,
      "duration": 30.0,
      "audio": true
    },
    "poster": "output/poster.jpg",
    "srt": "output/captions.srt"
  },
  "human_review": {
    "status": "approved",
    "reviewer": "검토자 이름",
    "conclusion": "사람이 확인한 결론 기록"
  }
}
```

실제 사람이 시청하지 않았으면 human_review.status를 awaiting_viewer, reviewer는 미지정으로 표기한다. 기술·증빙 검사를 모두 통과하고 최종 사람 승인만 없을 때 2를 반환한다. 이를 최종 승인으로 표기하지 않는다. 3은 사용자 브리프 응답 대기, 1은 오류, 0만 최종 승인이다.
