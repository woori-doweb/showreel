"""Validate documented delivery evidence and actual media streams; never renders."""
import argparse
import hashlib
import json
import math
import re
import subprocess
import sys
from datetime import datetime
from fractions import Fraction
from pathlib import Path

TEMPLATE = {
 "version": 1, "subject_type": "product", "narration": True,
 "stages": {k: {"status": "done", "evidence": "evidence/" + k + ".md"} for k in ("brief", "concept", "source", "timeline", "production", "qa", "delivery")},
 "concepts": [{"name": n, "score": s, "rationale": "평가 근거 기록"} for n, s in (("A", 8), ("B", 7), ("C", 6))],
 "sources": [{"claim": "검증할 주장", "source": "https://example.org/source", "evidence": "evidence/source.md"}],
 "creative_score": "creative-score.json",
 "timeline": {"audio_first": True, "audio": "assets/music.wav", "named_timeline": "Main audio-first", "evidence": "evidence/timeline.md"},
 "runs": {"research": "evidence/research.md", "copy-review": "evidence/copy-review.md", "scene": "evidence/scene.md", "blind-critique": "evidence/blind.md"},
 "blind_images": {"still_sheet": "evidence/stills.jpg", "strip": "evidence/strip.jpg"},
 "reviews": [{"role": "copy-review", "conclusion": "승인 근거 기록", "status": "approved"}, {"role": "blind-critique", "conclusion": "독립 검토 근거 기록", "status": "approved"}],
 "changes": {"fix_or_rebuild": False, "reworks": [], "post_fix_review": None},
 "qa": {"issues": [], "warnings": [{"id": "motion-1", "disposition": "accepted", "measurement": "정지 구간 00:02–00:04, 의도된 홀드", "reason": "호흡을 위한 연출", "evidence": "evidence/qa.md"}]},
 "features": {"stt": {"status": "done", "evidence": "evidence/stt.md"}, "paid_audio": {"used": False, "fallback": "assets/music.wav", "reason": "무료 라이선스 음원 사용"}, "image_choice": {"status": "done", "evidence": "evidence/image-choice.md"}, "visual_review": {"status": "done", "evidence": "evidence/visual-review.md"}, "reproducibility": {"status": "done", "evidence": "evidence/reproducibility.md"}},
 "deliverables": {"master": {"path": "output/master.mp4", "width": 1920, "height": 1080, "codec": "h264", "range": "tv", "fps": "30/1", "frames": 900, "duration": 30.0, "audio": True}, "share": {"path": "output/share.mp4", "width": 1920, "height": 1080, "codec": "h264", "range": "tv", "fps": "30/1", "frames": 900, "duration": 30.0, "audio": True}, "poster": "output/poster.jpg", "srt": "output/captions.srt"},
 "human_review": {"status": "approved", "reviewer": "검토자 이름", "conclusion": "사람이 확인한 결론 기록"}
}

VERDICTS = ('KEEP', 'FIX', 'REBUILD')

def number(x):
 return type(x) in (int, float) and math.isfinite(x)

def indexed(rows, label):
 if not isinstance(rows, list) or not rows: raise ValueError(label + ': nonempty array required')
 result = {}
 for row in rows:
  key = row.get('id') if isinstance(row, dict) else None
  if not isinstance(key, str) or not key.strip() or key in result: raise ValueError(label + ': invalid or duplicate id')
  result[key] = row
 return result

def unique_keys(pairs):
 result = {}
 for key,value in pairs:
  if key in result: raise ValueError('duplicate JSON field: ' + key)
  result[key] = value
 return result

def verdicts(text, scenes):
 """Read reviewer-authored rows, not a producer's restatement or prose keyword count."""
 mark = '```showreel-verdicts'; result = {}; legacy = {}; prose = text
 if mark in text:
  parts = re.fullmatch(r'(.*?)^```showreel-verdicts[ \t]*\n(.*?)\n```\s*', text, re.S | re.M)
  if not parts or text.count(mark) != 1: raise ValueError('invalid or nonterminal verdict block')
  for key, row in indexed(json.loads(parts[2], object_pairs_hook=unique_keys), 'verdicts').items():
   if row.get('verdict') not in VERDICTS: raise ValueError('invalid verdict: ' + key)
   result[key] = row['verdict']
  prose = parts[1]
 for line in prose.splitlines():
  cells = [x.strip().strip('*`').strip() for x in line.strip().strip('|').split('|')]
  if len(cells) < 2 or not re.search(r'\b(?:KEEP|FIX|REBUILD)\b', cells[1], re.I): continue
  label, action = cells[:2]
  span = re.match(r'(\d+(?:\.\d+)?)\s*(?:초|s)?\s*[-–—~]\s*(\d+(?:\.\d+)?)', label)
  key = next((k for k,s in scenes.items() if span and (s['start'],s['end']) == tuple(map(float, span.groups()))), label)
  found = re.findall(r'\b(?:KEEP|FIX|REBUILD)\b', action.upper())
  if len(found) != 1 or not re.match(r'^(?:KEEP|FIX|REBUILD)\b', action.upper()) or key in legacy: raise ValueError('ambiguous legacy verdict: ' + label)
  legacy[key] = found[0]
 if result and legacy and legacy != result: raise ValueError('conflicting structured and legacy verdicts')
 rows = result or legacy
 if rows.keys() != scenes.keys(): raise ValueError('verdict IDs do not cover timeline exactly: ' + ', '.join(rows))
 return rows, 'structured' if result else 'legacy Markdown'

def creative_checks(g, m, review, changes):
 """Compare timeline scenes, production score and original, sidecar-bound blind output."""
 def read_obj(p):
  obj = json.loads(p.read_text(encoding='utf-8-sig'), object_pairs_hook=unique_keys)
  if not isinstance(obj, dict): raise ValueError('expected JSON object')
  return obj
 tl = g.file('timeline.json', 'creative timeline')
 try:
  if not tl: raise ValueError('timeline.json required')
  timeline = read_obj(tl); scenes = indexed(timeline.get('scenes'), 'timeline.scenes')
  fps = timeline.get('fps'); cues = timeline.get('cues')
  if not number(fps) or fps <= 0 or not isinstance(cues, dict): raise ValueError('timeline fps/cues invalid')
  duration = timeline.get('duration'); last = 0
  if not number(duration) or duration <= 0: raise ValueError('timeline duration invalid')
  for k,s in scenes.items():
   if not all(number(s.get(f)) for f in ('start','end')) or not 0 <= s['start'] < s['end']: raise ValueError('invalid scene range: ' + k)
   if abs(s['start']-last) > .001: raise ValueError('unscored gap or overlap before ' + k)
   last = s['end']
  if abs(duration-last) > .001: raise ValueError('scenes must cover timeline duration')
  master = (m.get('deliverables') or {}).get('master') if isinstance(m.get('deliverables'),dict) else None
  if isinstance(master,dict) and (not number(master.get('duration')) or abs(master['duration']-duration) > .001 or Fraction(str(master.get('fps'))) != Fraction(str(fps))): raise ValueError('timeline duration/fps differs from master')
 except (OSError, ValueError, ZeroDivisionError) as e: g.fail('creative timeline: ' + str(e)); return
 score = g.file(m.get('creative_score'), 'creative_score (legacy/missing scores cannot pass)')
 if score:
  try:
   sheet = read_obj(score); g.text(sheet.get('cast'), 'creative_score.cast')
   rows = indexed(sheet.get('segments'), 'creative_score.segments')
   if rows.keys() != scenes.keys(): raise ValueError('segment IDs must match timeline exactly')
   for key,r in rows.items():
    label = 'creative_score.' + key + '.'
    for f in ('visual','texture','match_cut','sound','as_built'): g.text(r.get(f), label + f)
    q = r.get('cue'); at = cues.get(q) if isinstance(q, str) else None; seen = r.get('observed_s'); s = scenes[key]
    if not number(at) or not s['start'] <= at <= s['end']: g.fail(label + 'cue must resolve inside scene')
    elif not number(seen) or not s['start'] <= seen <= s['end'] or abs(seen-at) > 1/fps + 1e-9: g.fail(label + 'sync outside scene, exceeds one frame or not measured')
    mode = r.get('sync_mode'); audio_at = r.get('audio_observed_s')
    if mode == 'audiovisual':
     if isinstance(m.get('timeline'), dict) and m['timeline'].get('silent') is True: g.fail(label + 'silent timeline cannot have a measured audio cue')
     if not all(number(x) for x in (audio_at, seen, at)) or max(abs(audio_at-seen),abs(audio_at-at)) > 1/fps + 1e-9: g.fail(label + 'measured audio/visual sync exceeds one frame or missing')
    elif mode != 'visual_only' or audio_at is not None: g.fail(label + 'specify audiovisual or visual_only (no measured audio cue)')
    g.file(r.get('sync_evidence'), label + 'sync_evidence')
  except (OSError, ValueError) as e: g.fail('creative_score: ' + str(e))
 if not review: return  # runs.* already failed; never read an unbound substitute
 final, ended, text, images = review
 try:
  rows, fmt = verdicts(text, scenes)
  g.notes.append(f'{fmt} {final.relative_to(g.root)}: ' + ', '.join(f'{k}={v}' for k,v in rows.items()))
  for k,v in rows.items():
   if v != 'KEEP': g.fail(f'REVIEW_COPY: {k} {v} remains open in {final.relative_to(g.root)}')
 except ValueError as e: g.fail('REVIEW_COPY: final blind review: ' + str(e))
 main_images = m.get('blind_images')
 checked_images = {hashlib.sha256(p.read_bytes()).hexdigest() for k in ('still_sheet','strip') if isinstance(main_images,dict) and (p := g.file(main_images.get(k), 'blind_images.'+k))}
 if changes.get('fix_or_rebuild') is True:
  post = changes.get('post_fix_review')
  if not isinstance(post, dict) or g.file(post.get('evidence'), 'post_fix_review') != final: g.fail('post_fix_review must reference the last sidecar-bound blind review')
 # Do not let a manifest select an older all-KEEP round over a later failed/open run.
 for side in g.root.rglob('*.md.run.json'):
  if side == Path(str(final)+'.run.json'): continue
  try:
   if not side.resolve().is_relative_to(g.root): raise ValueError('outside project')
   d = read_obj(side)
   if d.get('role') != 'blind-critique': continue
   finished = d.get('finishedUtc')
   if not isinstance(finished, str) or not finished.endswith('Z'): raise ValueError('invalid finishedUtc')
   name = str(side.relative_to(g.root)); when = datetime.fromisoformat(finished[:-1]+'+00:00')
   if when >= ended: g.fail('REVIEW_COPY: selected blind review not uniquely last: ' + name); continue
   if type(d.get('exitCode')) is int and d['exitCode'] != 0:
    g.notes.append('Earlier FAILED blind run: ' + name); continue
   path = Path(str(side)[:-len('.run.json')]); g.run(str(path), 'blind-critique')
   if path not in g.blind_runs: continue
   _, _, earlier, old_images = g.blind_runs[path]
   try: old, mode = verdicts(earlier, scenes); summary = ', '.join(f'{k}={v}' for k,v in old.items()); unresolved = any(v != 'KEEP' for v in old.values())
   except ValueError: mode, summary, unresolved = 'legacy/unmapped', 'no verifiable all-KEEP', True
   g.notes.append(f'Earlier {mode} {name}: {summary}')
   if unresolved and (changes.get('fix_or_rebuild') is not True or not (images & checked_images).difference(old_images)): g.fail('prior open review requires recorded rework and fresh review images: ' + name)
  except (OSError, ValueError) as e: g.fail('review history ' + str(side.relative_to(g.root)) + ': ' + str(e))

class Gate:
 def __init__(self, project):
  self.root = Path(project).resolve(strict=True)
  if not self.root.is_dir(): raise ValueError("project must be a directory")
  self.errors = []
  self.notes = []
  self.blind_runs = {}
  self.ids = set()
  self.outputs = set()
 def fail(self, message): self.errors.append(message)
 def text(self, value, label):
  if not isinstance(value, str) or not value.strip(): self.fail(label + ": nonempty text required"); return False
  if value.strip().lower() in ("pending", "blocked", "unsupported", "todo", "tbd", "n/a"): self.fail(label + ": unresolved value"); return False
  return True
 def file(self, value, label):
  if not self.text(value, label): return None
  try:
   p = Path(value)
   p = (p if p.is_absolute() else self.root / p).resolve(strict=True)
   if not p.is_relative_to(self.root) or not p.is_file() or p.stat().st_size == 0: raise ValueError()
   return p
  except (OSError, ValueError, RuntimeError): self.fail(label + ": missing, empty, or outside project"); return None
 def evidence(self, obj, label):
  if not isinstance(obj, dict): self.fail(label + ": object required"); return
  if obj.get("status") != "done": self.fail(label + ": status must be done")
  self.file(obj.get("evidence"), label + ".evidence")
 def run(self, path, role):
  p = self.file(path, "runs." + role)
  if not p: return None
  try:
   side = Path(str(p) + ".run.json").resolve(strict=True)
   if not side.is_relative_to(self.root) or not side.is_file(): raise ValueError("sidecar outside project")
   d = json.loads(side.read_text(encoding="utf-8"))
   if not isinstance(d, dict): raise ValueError("sidecar must be object")
   if d.get("role") != role or d.get("runner") != "codex exec" or type(d.get("exitCode")) is not int or d["exitCode"] != 0: raise ValueError("role/runner/exitCode mismatch")
   times = []
   for key in ("startedUtc", "finishedUtc"):
    v = d.get(key)
    if not isinstance(v, str) or not v.endswith("Z"): raise ValueError(key + " must be UTC")
    times.append(datetime.fromisoformat(v[:-1] + "+00:00"))
   if times[0] > times[1]: raise ValueError("timestamps reversed")
   rid = d.get("runId")
   if not self.text(rid, role + ".runId") or rid in self.ids: raise ValueError("duplicate/invalid runId")
   self.ids.add(rid)
   content = p.read_bytes()
   digest = hashlib.sha256(content).hexdigest()
   if p in self.outputs or digest in self.outputs: raise ValueError("duplicate review/run output")
   self.outputs.update((p, digest))
   if d.get("outputSha256") != digest: raise ValueError("output hash mismatch")
   h = d.get("promptSha256")
   if not isinstance(h, str) or len(h) != 64 or any(c not in "0123456789abcdef" for c in h): raise ValueError("invalid prompt hash")
   images = d.get("images")
   if not isinstance(images, list): raise ValueError("images must be array")
   attached = set()
   for item in images:
    if not isinstance(item, dict): raise ValueError("invalid image")
    img = self.file(item.get("path"), role + ".image")
    if not img or item.get("sha256") != hashlib.sha256(img.read_bytes()).hexdigest(): raise ValueError("image hash mismatch")
    attached.add(img)
   if role == 'blind-critique':
    hashes = {i['sha256'] for i in images}
    if len(hashes) < 2: raise ValueError('two distinct image hashes required')
    self.blind_runs[p] = (p, times[1], content.decode('utf-8-sig').replace('\r\n','\n'), hashes)
   return attached
  except (OSError, ValueError, TypeError, json.JSONDecodeError) as e: self.fail(role + ".run.json: " + str(e)); return None
 def media(self, spec, label):
  if not isinstance(spec, dict): self.fail(label + ": object required"); return
  p = self.file(spec.get("path"), label + ".path")
  try:
   for k in ("width", "height", "frames"):
    if type(spec.get(k)) is not int or spec[k] <= 0: raise ValueError(k + " must be positive integer")
   if type(spec.get("duration")) not in (int, float) or not math.isfinite(spec["duration"]) or spec["duration"] <= 0: raise ValueError("invalid duration")
   if type(spec.get("audio")) is not bool: raise ValueError("audio must be boolean")
   if not self.text(spec.get("codec"), label + ".codec") or spec.get("range") not in ("tv", "pc"): raise ValueError("codec/range required")
   fps = Fraction(spec.get("fps", ""))
   if fps <= 0: raise ValueError("fps must be positive")
   if not p: return
   proc = subprocess.run(["ffprobe", "-v", "error", "-count_frames", "-show_streams", "-of", "json", str(p)], capture_output=True, text=True, timeout=120, check=True)
   streams = json.loads(proc.stdout)["streams"]
   video = [s for s in streams if s.get("codec_type") == "video" and not s.get("disposition", {}).get("attached_pic")]
   audio = [s for s in streams if s.get("codec_type") == "audio"]
   if len(video) != 1: raise ValueError("exactly one video stream required")
   v = video[0]
   checks = {"width": v.get("width"), "height": v.get("height"), "codec": v.get("codec_name"), "range": v.get("color_range"), "frames": int(v.get("nb_read_frames", "0"))}
   for k, actual in checks.items():
    if actual != spec[k]: self.fail(f"{label}.{k}: expected {spec[k]}, actual {actual}")
   if Fraction(v.get("avg_frame_rate", "0/1")) != fps or Fraction(v.get("r_frame_rate", "0/1")) != fps: self.fail(label + ".fps: stream rates differ from declared constant rate")
   duration = float(v["duration"])
   if not math.isfinite(duration) or abs(duration - spec["duration"]) > 0.001 or abs(duration - spec["frames"] / float(fps)) > 0.001: self.fail(label + ".duration: stream, declared duration and frame count disagree")
   if bool(audio) != spec["audio"]: self.fail(label + ".audio: stream presence mismatch")
  except (OSError, ValueError, TypeError, KeyError, ZeroDivisionError, subprocess.SubprocessError, json.JSONDecodeError) as e: self.fail(label + ": ffprobe/spec error: " + str(e))
 def validate(self, m):
  if not isinstance(m, dict): self.fail("manifest must be object"); return
  if m.get("version") != 1: self.fail("version must be 1")
  if m.get("subject_type") not in ("entity", "event", "product", "other"): self.fail("invalid subject_type")
  if type(m.get("narration")) is not bool: self.fail("narration must be boolean")
  stages = m.get("stages") if isinstance(m.get("stages"), dict) else {}
  for k in ("brief", "concept", "source", "timeline", "production", "qa", "delivery"): self.evidence(stages.get(k), "stages." + k)
  concepts = m.get("concepts")
  if not isinstance(concepts, list) or len(concepts) < 3: self.fail("at least three concepts required"); concepts = []
  names = set()
  for c in concepts:
   if not isinstance(c, dict): self.fail("concept must be object"); continue
   if self.text(c.get("name"), "concept.name"): names.add(c["name"].strip().casefold())
   if type(c.get("score")) not in (int, float) or not math.isfinite(c["score"]) or not 0 <= c["score"] <= 10: self.fail("concept.score must be 0..10")
   self.text(c.get("rationale"), "concept.rationale")
  if len(names) < 3: self.fail("three distinct concept names required")
  sources = m.get("sources")
  if not isinstance(sources, list) or not sources: self.fail("source trace required"); sources = []
  for s in sources:
   if not isinstance(s, dict): self.fail("invalid source"); continue
   self.text(s.get("claim"), "source.claim"); self.text(s.get("source"), "source.source"); self.file(s.get("evidence"), "source.evidence")
  t = m.get("timeline") if isinstance(m.get("timeline"), dict) else {}
  if t.get("audio_first") is not True: self.fail("timeline must be audio-first")
  silent = t.get('silent') is True and m.get('narration') is False
  if silent and t.get('audio') is not None: self.fail('silent timeline must omit audio')
  if not silent: self.file(t.get('audio'), 'timeline.audio')
  self.text(t.get('named_timeline'), 'timeline.named_timeline'); self.file(t.get('evidence'), 'timeline.evidence')
  runs = m.get("runs") if isinstance(m.get("runs"), dict) else {}
  roles = ["copy-review", "scene", "blind-critique"]
  if m.get("subject_type") in ("entity", "event", "product"): roles.append("research")
  elif "research" in runs: roles.append("research")
  attachments = {role: self.run(runs.get(role), role) for role in roles}
  imgs = m.get("blind_images") if isinstance(m.get("blind_images"), dict) else {}
  still = self.file(imgs.get("still_sheet"), "blind_images.still_sheet"); strip = self.file(imgs.get("strip"), "blind_images.strip")
  if still and strip and still == strip: self.fail("blind images must be distinct")
  if attachments.get("blind-critique") is not None and (not still or not strip or still not in attachments["blind-critique"] or strip not in attachments["blind-critique"]): self.fail("blind critique must attach both images")
  reviews = m.get("reviews")
  if not isinstance(reviews, list): reviews = []; self.fail("reviews required")
  for role in ("copy-review", "blind-critique"):
   found = [r for r in reviews if isinstance(r, dict) and r.get("role") == role]
   if len(found) != 1: self.fail(role + ": exactly one disposition required"); continue
   if found[0].get("status") != "approved": self.fail(role + ": must be approved")
   self.text(found[0].get("conclusion"), role + ".conclusion")
  ch = m.get("changes") if isinstance(m.get("changes"), dict) else {}
  if type(ch.get("fix_or_rebuild")) is not bool or not isinstance(ch.get("reworks"), list): self.fail("changes requires boolean fix_or_rebuild and reworks array")
  else:
   if ch["reworks"] and not ch["fix_or_rebuild"]: self.fail("reworks contradict fix_or_rebuild=false")
   if ch["fix_or_rebuild"]:
    if not ch["reworks"]: self.fail("fix/rebuild requires rework")
    for r in ch["reworks"]: self.evidence(r, "rework")
    self.evidence(ch.get("post_fix_review"), "post_fix_review")
   elif ch.get("post_fix_review") is not None: self.fail("post_fix_review contradicts fix_or_rebuild=false")
  final_path = self.file(runs.get('blind-critique'), 'final blind review')
  creative_checks(self, m, self.blind_runs.get(final_path), ch)
  qa = m.get("qa") if isinstance(m.get("qa"), dict) else {}
  for key in ("issues", "warnings"):
   if not isinstance(qa.get(key), list): self.fail("qa." + key + " must be array"); continue
   for item in qa[key]:
    if not isinstance(item, dict): self.fail("invalid QA entry"); continue
    self.text(item.get("id"), "qa.id"); self.text(item.get("measurement"), "qa.measurement"); self.text(item.get("reason"), "qa.reason"); self.file(item.get("evidence"), "qa.evidence")
    if item.get("disposition") not in (("resolved",) if key == "issues" else ("resolved", "accepted")): self.fail("unresolved QA " + key)
    if item.get("mandatory") is not None and type(item["mandatory"]) is not bool: self.fail("qa.mandatory must be boolean")
    if item.get("mandatory") is True and item.get("disposition") != "resolved": self.fail("mandatory QA condition cannot be accepted")
  f = m.get("features") if isinstance(m.get("features"), dict) else {}
  for key in ("image_choice", "visual_review", "reproducibility"): self.evidence(f.get(key), "features." + key)
  if m.get("narration") is True: self.evidence(f.get("stt"), "features.stt")
  elif f.get("stt") is not None: self.evidence(f.get("stt"), "features.stt")
  paid = f.get("paid_audio") if isinstance(f.get("paid_audio"), dict) else {}
  if type(paid.get("used")) is not bool: self.fail("paid_audio.used must be boolean")
  if not silent or paid.get('used') is not False or paid.get('fallback') is not None: self.file(paid.get('fallback'), 'paid_audio.fallback')
  self.text(paid.get('reason'), 'paid_audio.reason')
  d = m.get("deliverables") if isinstance(m.get("deliverables"), dict) else {}
  for k in ("master", "share"):
   if m.get("narration") is True and isinstance(d.get(k), dict) and d[k].get("audio") is not True: self.fail("narration requires audio in " + k)
   if silent and isinstance(d.get(k),dict) and d[k].get('audio') is not False: self.fail('silent timeline requires no audio stream in ' + k)
   self.media(d.get(k), "deliverables." + k)
  self.file(d.get("poster"), "deliverables.poster")
  if m.get("narration") is True: self.file(d.get("srt"), "deliverables.srt")
  elif d.get("srt") is not None: self.file(d.get("srt"), "deliverables.srt")
  h = m.get("human_review") if isinstance(m.get("human_review"), dict) else {}
  if h.get("status") != "approved": self.fail("human review must be approved")
  self.text(h.get("reviewer"), "human_review.reviewer"); self.text(h.get("conclusion"), "human_review.conclusion")

def main():
 parser = argparse.ArgumentParser(description=__doc__)
 parser.add_argument("project"); parser.add_argument("--manifest", required=True); parser.add_argument("--init", action="store_true")
 args = parser.parse_args()
 try:
  gate = Gate(args.project)
  path = Path(args.manifest)
  path = (path if path.is_absolute() else gate.root / path).resolve()
  if not path.is_relative_to(gate.root): raise ValueError("manifest outside project")
  if args.init:
   with path.open("x", encoding="utf-8") as f: json.dump(TEMPLATE, f, ensure_ascii=False, indent=2); f.write("\n")
   print("Initialized:", path); return 0
  with path.open(encoding="utf-8") as f: manifest = json.load(f)
  brief = subprocess.run([sys.executable, str(Path(__file__).with_name('brief_gate.py')), str(gate.root / 'brief-answers.json')], capture_output=True, text=True)
  if brief.returncode: print(brief.stdout or brief.stderr, file=sys.stderr); return brief.returncode
  gate.validate(manifest)
  for note in gate.notes: print('REVIEW:', note)
  if gate.errors == ['human review must be approved'] and manifest['human_review'].get('status') == 'awaiting_viewer':
   print('TECHNICAL_CHECKS_PASSED / AWAITING_VIEWER: no human sign-off has been recorded. Not a final approval.'); return 2
  if gate.errors:
   print('REVIEW_COPY: delivery is not approved.', file=sys.stderr)
   for e in gate.errors: print("FAIL:", e, file=sys.stderr)
   return 1
  print("PASS: evidence and stream checks passed; human judgment remains required")
  return 0
 except (OSError, ValueError, TypeError, RecursionError, UnicodeError, json.JSONDecodeError) as e:
  print("FAIL:", e, file=sys.stderr); return 1
if __name__ == "__main__": sys.exit(main())
