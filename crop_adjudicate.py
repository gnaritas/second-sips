#!/usr/bin/env python3
"""Native-resolution crop adjudication for the 6 open vision claims + og.png sign-off."""
import base64, json, os, subprocess, sys, time

HERE = os.path.dirname(os.path.abspath(__file__))
KEY = None
for line in open(os.path.expanduser("~/.hermes/.env"), encoding="utf-8"):
    if line.strip().startswith("OPENROUTER_API_KEY="):
        KEY = line.strip().split("=", 1)[1].strip().strip('"').strip("'")
assert KEY

CHECKS = [
    ("shots/v/about_mobile_bottom.png",
     "Bottom 320px of a 390px-wide full-page mobile capture (footer area). Claim: the lines 'Opening December 1, 2026 · 1230 State Street, Suite C', '1230 State Street, Suite C Santa Barbara, CA 93101', and 'hello@secondsips.com' are clipped/cut off. Are any words missing, cut mid-glyph, or unreadable? Line-wrap onto a new line is NOT a defect."),
    ("shots/v/thanks_mobile_bottom.png",
     "Bottom 320px of a 390px-wide mobile capture (footer). Claim: footer link row is 'not centered' and 'Privacy on a separate line', and 'Suite C appears on a new line'. Verify: is any text actually clipped or lost? Centered wrapped rows and text wrapping are NOT defects."),
    ("shots/v/privacy_head_right.png",
     "Right half of the page-head band at 1280px desktop, native res. Claim: the title 'Privacy Policy — Second Sips' is cut off on the right side of the viewport. Does any visible text touch or cross the right edge of the crop, and does the crop's right edge sit INSIDE a wider page (page total width 1280, this crop starts at x=640)? Answer whether the title is genuinely clipped."),
    ("shots/v/contact_map_region.png",
     "Region containing a Google Maps embed iframe on a 1280px desktop capture. Claim: 'the map iframe is cut off on the right side'. The iframe may show blank/gray tiles or a 'Google Maps' placeholder — that is a screenshot artifact, NOT a defect. Is the iframe BOX itself (border/rounded frame) complete inside the page, or does any part extend past the page edge?"),
    ("shots/v/notfound_mobile_top.png",
     "Top 320px of a 390px mobile capture (header + h1 'This page steeped too long.'). Claims: h1 'cut off on the right side' and nav links 'too close together' with a wrapped second row. Verify: is any glyph actually clipped at the right edge? Is pill spacing legibly tappable (pills have visible rounded outlines)? Wrapped centered nav rows are NOT a defect."),
    ("shots/v/notfound_head.png",
     "Top head band at 1280px desktop (404 page). Claim: nav links 'Vintage', 'About', 'Visit' sit 'slightly lower' than the others. Measure visually: are pill tops aligned on the same row baseline? Also confirm nothing overlaps."),
    ("public/og.png",
     "A 1200x630 social share card for a matcha/vintage shop. Audit it: is any text clipped or overlapping (headline, small kicker, address line, round stamp 'OPENING DEC 1 2026')? Is contrast readable (cream/white on deep green)? Answer CLEAN or DEFECT."),
]

results = []
for path, q in CHECKS:
    prompt = ("Answer in EXACTLY this format — first line the single word CLEAN (claim refuted / "
              "no defect) or DEFECT (a real defect exists). If DEFECT, add one line per concrete defect. "
              "Answer only after looking carefully at glyph edges, spacing, and alignment.\nQUESTION: " + q)
    b64 = base64.b64encode(open(path, "rb").read()).decode()
    body = json.dumps({"model": "google/gemini-2.5-flash", "temperature": 0.2,
                       "messages": [{"role": "user", "content": [
                           {"type": "text", "text": prompt},
                           {"type": "image_url", "image_url": {"url": "data:image/png;base64," + b64}}]}]})
    verdict = "ERROR"
    detail = ""
    for attempt in range(3):
        try:
            p = subprocess.run(["curl", "-s", "--max-time", "90", "https://openrouter.ai/api/v1/chat/completions",
                                "-H", "Authorization: Bearer " + KEY, "-H", "Content-Type: application/json",
                                "-d", body], capture_output=True, text=True, timeout=100)
            j = json.loads(p.stdout)
            txt = j["choices"][0]["message"]["content"].strip()
            lines = [l.strip() for l in txt.splitlines() if l.strip()]
            head = lines[0].upper() if lines else "ERROR"
            if head.startswith("DEFECT"):
                verdict, detail = "DEFECT", " | ".join(lines[1:])
            elif head.startswith("CLEAN"):
                verdict, detail = "CLEAN", " | ".join(lines[1:])
            else:
                verdict, detail = "AMBIG", txt[:160]
            break
        except Exception as e:
            time.sleep(3)
    results.append({"file": path, "verdict": verdict, "notes": detail})
    print(os.path.basename(path), verdict, detail[:220])

json.dump(results, open(os.path.join(HERE, "shots", "v", "crop-results.json"), "w"), indent=1)
bad = [r for r in results if r["verdict"] not in ("CLEAN",)]
print("CROPS DONE,", len(bad), "unresolved")
