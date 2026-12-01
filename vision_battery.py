#!/usr/bin/env python3
"""vision battery for Second Sips render sweep — OpenRouter gemini-2.5-flash, temp 0.2,
forced first-line CLEAN/DEFECT. Writes shots/vision-results.json incrementally.
Reads OPENROUTER_API_KEY from ~/.hermes/.env. Resamples desktop shots to 1265 wide."""
import base64
import glob
import json
import os
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
SHOTS = os.path.join(HERE, "shots")
OUT = os.path.join(SHOTS, "vision-results.json")

env = {}
for line in open(os.path.expanduser("~/.hermes/.env"), encoding="utf-8"):
    line = line.strip()
    if line.startswith("OPENROUTER_API_KEY="):
        env["key"] = line.split("=", 1)[1].strip().strip('"').strip("'")
if not env.get("key"):
    sys.exit("no OPENROUTER_API_KEY")
KEY = env["key"]

PROMPT = (
    "You are auditing a full-page screenshot of a small tea-room/vintage shop website. "
    "Desktop captures are 1280px wide; mobile captures are 390px wide.\n"
    "Answer in EXACTLY this format — first line must be the single word CLEAN or DEFECT. "
    "If DEFECT, follow with numbered lines, each one concrete layout/visual defect "
    "(overlap, misalignment, clipped/cut-off text, unreadable contrast, broken image, "
    "elements wider than the viewport, cramped/unusable spacing) with its location.\n"
    "Do NOT flag any of these (they are intentional or harness artifacts): centered footer "
    "text; rounded pill buttons; blank/gray map iframe tiles; the © year; single-column "
    "stacking on mobile; textarea resize handles; underlined mailto links; letter-spaced "
    "small-caps labels; dark section bands; italic quotes; dashed dividers; a 404 page's "
    "sparse content."
)

files = sorted(glob.glob(os.path.join(SHOTS, "*.png")))
results = []
if os.path.exists(OUT):
    results = json.load(open(OUT))
done = {r["file"] for r in results}

for f in files:
    name = os.path.basename(f)
    if name in done:
        continue
    tmp = f
    if name.endswith("_desktop.png"):
        tmp = f.replace(".png", "_1265.png")
        subprocess.run(["sips", "--resampleWidth", "1265", f, "--out", tmp],
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=True)
    b64 = base64.b64encode(open(tmp, "rb").read()).decode()
    body = json.dumps({
        "model": "google/gemini-2.5-flash",
        "temperature": 0.2,
        "messages": [{"role": "user", "content": [
            {"type": "text", "text": PROMPT},
            {"type": "image_url", "image_url": {"url": "data:image/png;base64," + b64}},
        ]}],
    })
    verdict, claims = "ERROR", []
    for attempt in range(3):
        try:
            p = subprocess.run(
                ["curl", "-s", "--max-time", "120", "https://openrouter.ai/api/v1/chat/completions",
                 "-H", "Authorization: Bearer " + KEY, "-H", "Content-Type: application/json",
                 "-d", body],
                capture_output=True, text=True, timeout=130)
            j = json.loads(p.stdout)
            txt = j["choices"][0]["message"]["content"].strip()
            lines = [l.strip() for l in txt.splitlines() if l.strip()]
            head = lines[0].upper() if lines else "ERROR"
            if head.startswith("DEFECT"):
                verdict = "DEFECT"
                claims = lines[1:]
            elif head.startswith("CLEAN"):
                verdict = "CLEAN"
            else:
                verdict = "AMBIG"
                claims = lines[:3]
            break
        except Exception as e:
            print("retry", name, e, file=sys.stderr)
            time.sleep(3)
    rec = {"file": name, "verdict": verdict, "claims": claims}
    results.append(rec)
    json.dump(results, open(OUT, "w"), indent=1)
    print(name, verdict, ("| " + " ; ".join(claims)) if claims else "")

n_def = sum(1 for r in results if r["verdict"] != "CLEAN")
print("BATTERY DONE", len(results), "shots,", n_def, "non-clean")
