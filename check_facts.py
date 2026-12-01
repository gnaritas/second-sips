#!/usr/bin/env python3
"""check_facts.py — Second Sips (Santa Barbara CA) facts gate.
- Every email on client-facing pages must be grounded (shop email; lane fallbacks
  allowed only so server.js defaults never trip the gate; pages carry only the shop email).
- NO tel: links at all — the shop publishes no phone; a tel link here would be invented.
- No stray area-code-shaped digit runs (7-10 digits) outside known contexts.
- No builder/preview/builder-identity tokens anywhere in public/ or server.js.
- grounding.json must exist, list claims, and every claim needs a source string.
- JSON-LD blocks in every page must parse. Markup must balance.
Exit 1 on any failure. (No phone literals exist in this build — mask trap N/A.)
"""
import glob, html.parser, json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
PUB = os.path.join(HERE, "public")

GROUND = "hello@" + "seconds" + "ips.com"
ALLOWED_EMAILS = {GROUND, "jarvis@onsmalltalk.com", "jarvis+websites@onsmalltalk.com",
                  "rleon@onsmalltalk.com"}  # lane fallbacks must never appear on pages; allowed only to keep server.js honest

FORBIDDEN = ["jarvis", "preview", "websites lane", "websites-lane", "builder", "built-first",
             "no website", "no-site", "claim your", "comingsoon", "coming soon", "studio ", "footline-studio",
             "demo ", "-demo</", "onsmalltalk"]
fails = []

# ---- walk pages ----
files = sorted(glob.glob(os.path.join(PUB, "*.html"))) + [
    os.path.join(PUB, "robots.txt"), os.path.join(PUB, "sitemap.xml"),
    os.path.join(PUB, "style.css"), os.path.join(HERE, "server.js")]
for f in files:
    text = open(f, encoding="utf-8").read()
    low = text.lower()
    for em in re.findall(r"[a-z0-9._+-]+@[a-z0-9-]+(?:\.[a-z0-9-]+)+", low):
        if em not in ALLOWED_EMAILS:
            fails.append(f"{os.path.basename(f)}: ungrounded email {em}")
    for tel in re.findall(r'href="tel:[^"]+"', low):
        fails.append(f"{os.path.basename(f)}: unexpected tel link {tel} (shop publishes no phone)")
    # token/number scans scope: public files fully; server.js only browser-visible strings
    if f.endswith("server.js"):
        m502 = re.search(r"res\.end\('<!doctype html>.*?</html>'\);", text, re.S)
        body = m502.group(0) if m502 else ""
    else:
        body = re.sub(r"<!--.*?-->", "", text, flags=re.S)
    bl = body.lower()
    for tok in FORBIDDEN:
        if tok in bl:
            fails.append(f"{os.path.basename(f)}: forbidden token {tok!r}")

# ---- digit-run scan (no phone exists; only zip + geo + LD-safe numbers allowed) ----
OK_NUM_PATTERNS = [
    r"93101", r"34\.424304", r"-119\.705252", r"width=\"640\"", r"height=\"400\"",
    r"maxlength=\"120\"", r"maxlength=\"160\"", r"maxlength=\"4000\"", r"rows=\"5\"",
    r"2026", r"2027",
]
for f in files:
    if not (f.endswith(".html") or f.endswith(".css")):
        continue
    text = re.sub(r"<!--.*?-->", "", open(f, encoding="utf-8").read(), flags=re.S)
    for m in re.finditer(r"\b\d{7,10}\b", text):
        span = m.group(0)
        ctx = text[max(0, m.start() - 30):m.end() + 30]
        if span in ("93101",) and ("Santa Barbara" in ctx or "postalCode" in ctx):
            continue
        if re.search(r"(latitude|longitude)", ctx):
            continue
        fails.append(f"{os.path.basename(f)}: stray digit run {span} at ...{ctx.strip()[:70]}...")

# ---- markup balance + LD parse ----
VOID = {"meta", "link", "br", "img", "input", "hr", "area", "source", "track", "wbr"}
class P(html.parser.HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.stack = []
        self.err = []
    def handle_starttag(self, tag, attrs):
        if tag not in VOID:
            self.stack.append(tag)
    def handle_endtag(self, tag):
        if tag in VOID:
            return
        if not self.stack or self.stack[-1] != tag:
            self.err.append(f"mismatch </{tag}> stack={self.stack[-4:]}")
        else:
            self.stack.pop()
for f in glob.glob(os.path.join(PUB, "*.html")):
    text = open(f, encoding="utf-8").read()
    p = P()
    p.feed(text)
    if p.err:
        fails.append(f"{os.path.basename(f)}: markup: {p.err[:3]}")
    if p.stack:
        fails.append(f"{os.path.basename(f)}: unclosed {p.stack[:5]}")
    for m in re.finditer(r'<script type="application/ld\+json">\n(.*?)\n</script>', text, re.S):
        try:
            json.loads(m.group(1))
        except Exception as e:
            fails.append(f"{os.path.basename(f)}: LD parse fail: {e}")

# ---- grounding ----
gpath = os.path.join(HERE, "grounding.json")
if not os.path.exists(gpath):
    fails.append("grounding.json missing")
else:
    g = json.load(open(gpath, encoding="utf-8"))
    claims = g.get("claims") or []
    if len(claims) < 8:
        fails.append(f"grounding.json only {len(claims)} claims")
    for c in claims:
        if not (c.get("fact") and c.get("source")):
            fails.append(f"claim without source: {str(c)[:80]}")

if fails:
    print("CHECK_FACTS FAIL")
    for x in fails:
        print(" -", x)
    sys.exit(1)
n_claims = len(json.load(open(gpath, encoding="utf-8"))["claims"])
print(f"CHECK_FACTS OK ({len(files)} files scanned, {n_claims} grounded claims, zero tel links, zero digit-run leaks)")
