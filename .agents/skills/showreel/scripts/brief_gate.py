#!/usr/bin/env python3
"""Validate five explicitly user-approved Showreel decisions; never infer answers."""
import json
import re
import sys
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

QUESTIONS = {
    "subject": "주제·목적·대상과 반드시 전달할 메시지는 무엇인가요?",
    "mood": "원하는 분위기·테마는 무엇인가요? 예: 따뜻하고 진솔하게 / 역동적이고 선명하게 / 직접 입력",
    "format": "영상 길이와 화면비를 함께 확인해 주세요. 예: 60초·16:9 / 30초·9:16 / 직접 입력 (요청에 길이가 있으면 그 길이를 제시해 확인)",
    "images": "이미지는 어떤 방식으로 사용할까요? 예: 제공 자료 / 생성 이미지 / 그래픽만 / 혼합 / 직접 입력",
    "audio": "내레이션·보이스와 음악은 어떻게 할까요? 예: 무내레이션 / 제공 녹음 / 차분한 저음·단정한 여성·활기찬 한국어 보이스. 음악·효과음 또는 무음도 선택하세요. 호스팅·유료 보이스는 후보일 뿐이며 별도 이용 허락과 실제 가용성 확인 전에는 사용하지 않습니다.",
}
BAD = {"pending", "todo", "tbd", "unknown", "n/a", "na", "none", "null", "미정", "대기", "모름", "없음", "-", "?"}

def valid_text(value):
    return (isinstance(value, str) and bool(value.strip())
            and value.strip().casefold() not in BAD
            and not re.fullmatch(r"[\s.?!_\-…]+", value))

def main():
    data = None
    problem = None
    if len(sys.argv) != 2:
        problem = "사용법: python brief_gate.py PATH_TO_JSON"
    else:
        try:
            data = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8-sig"))
        except (OSError, ValueError) as exc:
            problem = f"답변 파일을 읽을 수 없습니다: {exc}"
    decisions = data.get("decisions", {}) if isinstance(data, dict) else {}
    if not isinstance(decisions, dict):
        decisions = {}
    missing = []
    for key in QUESTIONS:
        item = decisions.get(key)
        if not (isinstance(item, dict) and valid_text(item.get("answer"))
                and item.get("source") == "user" and item.get("approved") is True):
            missing.append(key)
    if problem or missing:
        print("WAITING_FOR_USER")
        if problem:
            print(problem)
        print("다음 항목에 사용자가 직접 답하고 각각 명시적으로 승인해 주세요.")
        for key in missing:
            print(f"[{key}] {QUESTIONS[key]}")
        print("MISSING_IDS=" + ",".join(missing))
        return 3
    print("BRIEF_APPROVED: 다섯 결정에 대한 사용자 답변과 승인을 확인했습니다.")
    return 0

if __name__ == "__main__":
    sys.exit(main())
