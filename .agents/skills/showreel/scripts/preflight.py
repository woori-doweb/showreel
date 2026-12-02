#!/usr/bin/env python3
"""Inspect local runtime capabilities. --offline never contacts external services."""
import argparse
import importlib.util
import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent

def run(cmd, timeout=20):
    try:
        exe = shutil.which(cmd[0]) or cmd[0]
        # Windows command shims need the system command interpreter.
        if os.name == "nt" and exe.lower().endswith((".cmd", ".bat")):
            cmd = [os.environ.get("COMSPEC", "cmd.exe"), "/d", "/c", exe, *cmd[1:]]
        else:
            cmd = [exe, *cmd[1:]]
        r = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=timeout, cwd=HERE)
        return r.returncode, (r.stdout + r.stderr).strip()
    except (OSError, subprocess.SubprocessError) as e:
        return 127, str(e)

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--voice", default="ibCGc01503OQd2R6i1n1")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--offline", action="store_true")
    a = ap.parse_args()
    rows, fix, caps = [], [], {}
    def row(name, ok, info, how=None):
        rows.append(("✓" if ok else "✗", name, info))
        if not ok and how: fix.append(f"{name}: {how}")
    def command(name, args):
        code, out = run([name, *args])
        return code == 0, out
    node, out = command("node", ["--version"])
    row("node", node, out.splitlines()[0] if out else "없음", "Node를 PATH에 추가")
    ff, out = command("ffmpeg", ["-hide_banner", "-filters"])
    filters = {f: bool(re.search(r"(?m)^\s*[.A-Z|]{3}\s+" + re.escape(f) + r"\s", out)) for f in ("loudnorm", "ebur128", "tmix", "freezedetect", "signalstats", "scale", "format")}
    row("ffmpeg", ff and all(filters.values()), "누락: " + ", ".join(k for k,v in filters.items() if not v) if ff and not all(filters.values()) else ("필수 필터 있음" if ff else out), "필수 필터가 포함된 ffmpeg를 PATH에 추가")
    probe, out = command("ffprobe", ["-version"])
    row("ffprobe", probe, out.splitlines()[0] if out else "없음", "ffprobe를 PATH에 추가")
    paths = [os.environ.get("REEL_CHROME_PATH"), shutil.which("google-chrome"), shutil.which("chromium"), shutil.which("chromium-browser"), "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"]
    for base in (os.environ.get("PROGRAMFILES"), os.environ.get("PROGRAMFILES(X86)"), os.environ.get("LOCALAPPDATA")):
        if base: paths.append(str(Path(base) / "Google/Chrome/Application/chrome.exe"))
    chrome = next((str(p) for p in paths if p and Path(p).is_file()), None)
    row("Chrome", bool(chrome), chrome or "없음", "REEL_CHROME_PATH 또는 시스템 Chrome 설정")
    pw, out = command("node", ["-e", "require.resolve('playwright-core')"] ) if node else (False, "node 없음")
    row("playwright-core", pw, "정상" if pw else out, "node_modules 또는 NODE_PATH에 playwright-core 설정")
    py = {}
    for mod in ("numpy", "PIL"):
        try:
            __import__(mod); py[mod] = True
        except (ImportError, OSError) as e:
            py[mod] = False
            row("python " + mod, False, str(e), f"{sys.executable}에서 {mod} 사용 가능하게 설정")
    if all(py.values()): row("python numpy·Pillow", True, sys.executable)
    from new_project import find_korean_font
    font = find_korean_font()
    row("한글 폰트", bool(font), str(font) if font else "로컬 폰트 없음", "NotoSansKR-VF.ttf 또는 PretendardVariable.ttf 설치")
    swift = sys.platform == "darwin" and bool(shutil.which("swiftc"))
    row("누끼(macOS Vision)", swift, "가능" if swift else "macOS와 Swift 필요 (선택 사항)")
    codex = shutil.which("codex")
    row("codex CLI", bool(codex), codex or "없음", "codex 실행 파일을 PATH에 추가")
    skill_roots = [Path.cwd() / ".agents/skills", *(p / ".agents/skills" for p in HERE.parents), Path.home() / ".agents/skills", Path(os.environ.get("CODEX_HOME", str(Path.home() / ".codex"))) / "skills"]
    image_skill = any((root / "codex-image" / "SKILL.md").is_file() for root in skill_roots)
    row("스킬 codex-image", image_skill, "있음" if image_skill else "없음 (선택 사항)")
    # Login status is local; in offline mode do not invoke even a CLI that could contact a service.
    login = None
    if codex and not a.offline:
        login, out = command("codex", ["login", "status"])
        row("codex 로그인", login, out.splitlines()[0] if out else "확인 불가")
    import eleven
    key = bool(eleven.api_key())
    row("ElevenLabs API 키", key, "설정됨; 유효성·요금제 미확인" if key else "없음 (선택 사항)")
    caps.update(render=bool(node and ff and all(filters.values()) and probe and chrome and pw), ffmpeg=ff, ffprobe=probe, filters=filters, chrome=bool(chrome), playwright=pw, python=py, korean_font=bool(font), cutout=swift, codex=bool(codex), codex_login=login, image_gen=(bool(login and image_skill) if login is not None else None), narration=None if key else False, music_api=None, elevenlabs_key=key, offline=a.offline)
    if a.json:
        print(json.dumps({"rows": rows, "fix": fix, "caps": caps}, ensure_ascii=False, indent=1))
    else:
        for mark, name, info in rows: print(f"{mark} {name}: {info}")
        if fix: print("\n고칠 것:\n  - " + "\n  - ".join(fix))

if __name__ == "__main__": main()
