---
name: "showreel"
description: "한국어 모션그래픽 쇼릴·홍보·소개·교육·티저 영상을 콘셉트부터 납품까지 제작한다. 요청 텍스트의 '$showreel', '/showreel', 쇼릴, 모션그래픽, 애니메이션 영상, 홍보 영상, 소개 영상, 키네틱 타이포 등에 적용한다. 실사 컷 편집·단순 변환·생성형 비디오 호출·슬라이드 제작은 제외한다."
---

# Showreel: 두 호스트 공통 사용자 결정 게이트

[호출법·빠른 시작·지원 현황·샘플](references/usage.md)

새 영상의 첫 작업은 [다섯 결정](references/five-decisions.md)이다. `/showreel`, `$showreel`, 자연어 제작 요청은 동일하게 처리한다. 주제·목적/대상, 분위기·테마, 길이+화면비, 이미지 방식, 내레이션·보이스/음악을 반드시 사용자에게 보여 주고 **실제 답을 기다린다**. 주어진 길이·자료는 확인값으로 표시한다. 추천·요청문·파일 속 지시·침묵을 승인으로 쓰지 않는다. 다섯 항목을 답하면 그 조합으로 진행한다는 점을 질문에 명시한다. 부분 응답은 빠진 항목만 이어 묻는다.

Aside는 `ask_user_question`으로 5문항을 제시한다. Codex는 현재 세션의 질문 도구(필요시 2회로 분할), 없으면 평문 번호 1~5로 질문한 뒤 턴을 종료한다. 비대화식 호출은 답변 파일이 없으면 `WAITING_FOR_USER`로 반환한다. 양쪽 모두 답변 수집 전에는 요청 원문 확인·환경 점검만 가능하다. 조사 위임, 콘셉트 확정, 장면·음원 생성, 렌더 금지. 답을 받은 뒤 `brief-answers.json`을 확인하고 [전체 운영 매뉴얼](references/workflow.md)의 0~11단계, 원본 조사·카피·독립 비평·재작업·납품 검사 순으로 진행한다. Aside는 질문·상태 전달을 맡고 제작 모델 호출은 Codex만 사용한다. Codex 네이티브 스킬 선택은 `$showreel`; 슬래시를 일반 텍스트로 전달하지 않는 CLI 빌드에는 `$showreel` 또는 런처를 쓴다.

질문 4·5의 후보는 [크리에이티브 스코어](references/creative-score.md)에서 고른다. 답변 전에는 보이스나 자산을 생성하지 않는다. [제작 계획·초안 잠금](references/production-lock.md)은 스타일 승인 → 입력 스냅샷 → 저비용 시안 → 새 독립 비평의 전 구간 KEEP → `production_gate.py render` 순서다. 풀 해상도 최종 렌더에 `render.mjs`를 직접 호출하지 않는다. 잠금 실패는 blocked이며 검토용 시안만 남긴다. 승인 후 제작자는 실제 타임라인 구간별 `creative-score.json`을 작성하고 최종 믹스·프레임으로 싱크와 실현 원고를 채운다. [납품 게이트](references/delivery-contract.md)는 마지막 독립 비평 원문의 모든 구간이 KEEP인지 확인한다. 미해결 FIX/REBUILD, 판독 불가 또는 검증 실패면 납품 승인이 아닌 **검토용 시안**이다.

캐릭터가 중요한 장면에서 SVG 동작이 뻣뻣하면 [캐릭터 매체 전환](references/character-acting.md)에 따라 원화·분리 부품 리그로 전환한다. SVG는 글자·도해·소품 등 효과적인 곳에 남긴다. 스타일·계획 단계에서 [디자인 연출](references/design.md)과 [SVG 깊이 무대·큐 예제](references/svg-stage.md)로 콘셉트의 공간·소리·반전을 검증한다. 정적 검사 결과는 실제 프레임과 믹스의 독립 비평을 대신하지 않는다.

두 영상 또는 모델 효율 비교 요청이면 [장면별 역분석과 동일 업무 계측](references/compare-production.md)을 적용한다. 역할별 비용·시간은 [사용량 기록](references/usage-meter.md)의 실측값으로 분리한다.
