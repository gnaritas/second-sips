#!/usr/bin/env python3
"""build_pages.py — deterministic generator for Second Sips (Santa Barbara CA).
Emits public/*.html (9 pages) + style.css + sitemap.xml + robots.txt.
Facts-only copy: every claim traces to grounding.json. Unknowns omitted
(no phone, no hours, no prices — none published).
Run: python3 build_pages.py
"""
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
PUB = os.path.join(HERE, "public")
ORIGIN = "https://second-sips-demo.up.railway.app"
BUILT = "2026-11-30"

SITE = "Second Sips"
LONG_NAME = "Second Sips - Matcha & Vintage - Santa Barbara"
STREET = "1230 State Street, Suite C"
LOCALITY = "Santa Barbara"
REGION = "CA"
ZIP = "93101"
LAT, LON = 34.424304, -119.705252
EMAIL = "hello@secondsips.com"
MAPQ = "1230+State+St+Suite+C,+Santa+Barbara,+CA+93101"
DIRECTIONS = "https://www.google.com/maps/search/?api=1&query=1230+State+St+Suite+C+Santa+Barbara+CA+93101"
MAP_EMBED = "https://www.google.com/maps?q=" + MAPQ + "&output=embed"
OG = ORIGIN + "/og.png"
SELF_DOMAIN = "https://secondsips.com/"
OPEN_LINE = "Opening December 1, 2026"
FOOT_TAG = "Matcha. Vintage. Santa Barbara."  # the shop's own published line (secondsips.com hero)


def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def ld(obj):
    return '<script type="application/ld+json">\n' + json.dumps(obj, indent=2, ensure_ascii=False) + "\n</script>"


ORG = {
    "@type": ["CafeOrTea", "ClothingStore"],
    "@id": ORIGIN + "/#second-sips",
    "name": LONG_NAME,
    "alternateName": "Second Sips",
    "image": OG,
    "email": EMAIL,
    "url": ORIGIN + "/",
    "address": {
        "@type": "PostalAddress",
        "streetAddress": STREET,
        "addressLocality": LOCALITY,
        "addressRegion": REGION,
        "postalCode": ZIP,
        "addressCountry": "US",
    },
    "geo": {"@type": "GeoCoordinates", "latitude": LAT, "longitude": LON},
    "hasMap": DIRECTIONS,
    "servesCuisine": ["Japanese-style tea", "Matcha"],
    "sameAs": [SELF_DOMAIN],
}

EVENT = {
    "@type": "Event",
    "name": "Second Sips opens — 1230 State Street, Santa Barbara",
    "startDate": "2026-12-01",
    "eventAttendanceMode": "https://schema.org/OfflineEventAttendanceMode",
    "eventStatus": "https://schema.org/EventScheduled",
    "location": {
        "@type": "Place",
        "name": "Second Sips",
        "address": {
            "@type": "PostalAddress",
            "streetAddress": STREET,
            "addressLocality": LOCALITY,
            "addressRegion": REGION,
            "postalCode": ZIP,
            "addressCountry": "US",
        },
    },
    "performer": {"@id": ORIGIN + "/#second-sips"},
}

FAQ = {
    "@type": "FAQPage",
    "mainEntity": [
        {
            "@type": "Question",
            "name": "When does Second Sips open?",
            "acceptedAnswer": {"@type": "Answer", "text": "Second Sips opens December 1, 2026 at 1230 State Street, Suite C in downtown Santa Barbara."},
        },
        {
            "@type": "Question",
            "name": "What do you serve?",
            "acceptedAnswer": {"@type": "Answer", "text": "Specialty matcha lattes (including classic ceremonial and Earl Grey), your choice of matcha, daily pour-overs, iced green and black teas, and house lemonade — sweetened only with natural sugars such as raw honey or maple syrup."},
        },
        {
            "@type": "Question",
            "name": "Do you sell vintage clothing?",
            "acceptedAnswer": {"@type": "Answer", "text": "Yes — carefully curated vintage clothing, imported internationally, sold in the same room as the tea. Spend $25 or more on vintage for 15% off one drink, or $100 or more for $5 off one drink."},
        },
        {
            "@type": "Question",
            "name": "Where exactly are you?",
            "acceptedAnswer": {"@type": "Answer", "text": "1230 State Street, Suite C, Santa Barbara, CA 93101 — on State Street at the Victoria/Anapamu corner, downtown."},
        },
    ],
}

MENU_LD = {
    "@type": "Menu",
    "@id": ORIGIN + "/menu#menu",
    "name": "Second Sips Menu",
    "url": ORIGIN + "/menu",
    "hasMenuItem": [
        {"@type": "MenuItem", "name": "Classic Ceremonial Matcha Latte", "description": "A matcha latte built on a ceremonial grade."},
        {"@type": "MenuItem", "name": "White Rabbit Matcha Latte"},
        {"@type": "MenuItem", "name": "Earl Grey Matcha Latte"},
        {"@type": "MenuItem", "name": "Build-Your-Own Matcha", "description": "Choose your own matcha."},
        {"@type": "MenuItem", "name": "Daily Pour-Over"},
        {"@type": "MenuItem", "name": "Iced Green and Black Teas"},
        {"@type": "MenuItem", "name": "House Lemonade"},
    ],
}


def svc(name, slug, desc):
    return {
        "@type": "Service",
        "@id": ORIGIN + "/" + slug + "#service",
        "name": name,
        "description": desc,
        "serviceType": name,
        "provider": {"@id": ORIGIN + "/#second-sips"},
        "areaServed": {
            "@type": "City",
            "name": LOCALITY,
            "address": {"@type": "PostalAddress", "addressLocality": LOCALITY, "addressRegion": REGION},
        },
    }


NAV = [
    ("/", "Home"),
    ("/menu", "Menu"),
    ("/matcha", "Matcha"),
    ("/vintage", "Vintage"),
    ("/about", "About"),
    ("/contact", "Visit"),
]


def crumb(path, title):
    items = [ORIGIN + "/"]
    labels = ["Second Sips"]
    if path != "/":
        items.append(ORIGIN + path)
        labels.append(title)
    return {
        "@type": "BreadcrumbList",
        "itemListElement": [
            {"@type": "ListItem", "position": i + 1, "name": n, "item": u}
            for i, (u, n) in enumerate(zip(items, labels))
        ],
    }


def page(path, title, desc, body, extra_ld=(), form=False):
    links = "\n".join(
        '<a class="navlink' + (' current"' if path == p else '"') + ' href="' + p + '">' + esc(n) + "</a>"
        for p, n in NAV
    )
    ldblocks = [ORG, crumb(path, title.split(" — ")[0])] + list(extra_ld)
    canonical = ORIGIN + path
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(title)}</title>
<meta name="description" content="{esc(desc)}">
<meta name="robots" content="noindex, nofollow">
<link rel="canonical" href="{canonical}">
<meta property="og:title" content="{esc(title)}">
<meta property="og:description" content="{esc(desc)}">
<meta property="og:type" content="website">
<meta property="og:url" content="{canonical}">
<meta property="og:image" content="{OG}">
<meta property="og:site_name" content="{esc(SITE)}">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{esc(title)}">
<meta name="twitter:description" content="{esc(desc)}">
<meta name="twitter:image" content="{OG}">
<link rel="alternate icon" type="image/png" href="/pixel.gif">
<link rel="icon" type="image/svg+xml" href="/favicon.svg">
<link rel="stylesheet" href="/style.css">
<!-- BUILT-{BUILT} -->
{ldblocks and chr(10).join(ld(b) for b in ldblocks)}
</head>
<body>
<a class="skip" href="#main">Skip to content</a>
<header class="site">
  <a class="brand" href="/">Second Sips<span class="brand-sub">Santa Barbara</span></a>
  <nav aria-label="Main">{links}</nav>
</header>
<main id="main">
{body}
</main>
<footer>
  <div class="foot-grid">
    <div class="foot-brand">
      <p class="foot-name">Second Sips</p>
      <p class="foot-tag">{esc(FOOT_TAG)}</p>
      <p class="foot-open">{esc(OPEN_LINE)} · 1230 State Street, Suite C</p>
    </div>
    <div class="foot-nap">
      <p>1230 State Street, Suite C<br>Santa Barbara, CA {ZIP}</p>
      <p><a href="mailto:{EMAIL}">{EMAIL}</a></p>
    </div>
    <nav class="foot-links" aria-label="Footer">
      <a href="/menu">Menu</a> <a href="/matcha">Matcha</a> <a href="/vintage">Vintage</a>
      <a href="/about">About</a> <a href="/contact">Visit</a> <a href="/privacy">Privacy</a>
    </nav>
  </div>
  <p class="footline">© 2026 Second Sips · secondsips.com · {EMAIL}</p>
</footer>
</body>
</html>
"""


def cta_row(items):
    spans = " ".join('<a class="btn ' + kind + '" href="' + href + '">' + esc(txt) + "</a>" for href, txt, kind in items)
    return '<p class="ctas">' + spans + "</p>"


# ---------------- page bodies ----------------

HOME_BODY = """<section class="hero">
  <div class="wrap">
    <p class="kicker">Specialty Matcha · Curated Vintage · Downtown Santa Barbara</p>
    <h1>Matcha, poured with intention. Vintage, chosen with the same care.</h1>
    <p class="lede">Second Sips brings a specialty matcha bar and a carefully curated vintage rack into one room on State Street. {OPEN_LEDE} at 1230 State Street, Suite C, at the Victoria/Anapamu corner.</p>
    {HOME_CTAS}
    <p class="email-line">Or write us: <a href="mailto:{EMAIL_A}">{EMAIL_A}</a></p>
  </div>
</section>

<section class="wrap values">
  <div class="card">
    <p class="card-kicker">Tea first</p>
    <h2>Japanese matcha and tea</h2>
    <p>Matcha lattes, pour-overs, iced green and black teas, and house lemonade — sweetened only with natural sugars such as raw honey or maple syrup, whisked in at precisely measured ratios.</p>
    <p><a href="/menu">See the menu →</a></p>
  </div>
  <div class="card">
    <p class="card-kicker">Threads with history</p>
    <h2>Curated vintage clothing</h2>
    <p>Carefully curated vintage, imported internationally — a rack built on fabric, cut, and provenance, gathered by someone who has been thrifting since she was five.</p>
    <p><a href="/vintage">Browse the idea →</a></p>
  </div>
  <div class="card">
    <p class="card-kicker">More than a shop</p>
    <h2>Tea, threads, community</h2>
    <p>A space focused on Japanese tea, vintage fashion, sustainability, art, and community — right in downtown Santa Barbara.</p>
    <p><a href="/about">The story →</a></p>
  </div>
</section>

<section class="strip">
  <div class="wrap strip-grid">
    <div>
      <p class="strip-kicker">The rewards</p>
      <h2>Vintage buys earn your next sip</h2>
      <p class="strip-lead">Find something worth wearing, then sit down for tea.</p>
    </div>
    <div class="strip-tiers">
      <div class="tier"><span class="tier-num">$25+</span><span class="tier-txt">spend on vintage, get 15% off one drink</span></div>
      <div class="tier"><span class="tier-num">$100+</span><span class="tier-txt">spend on vintage, get $5 off one drink</span></div>
    </div>
  </div>
</section>

<section class="wrap faq">
  <p class="kicker">Good questions</p>
  <h2>Before you visit</h2>
  <dl>
    <dt>When does Second Sips open?</dt>
    <dd>December 1, 2026, at 1230 State Street, Suite C in downtown Santa Barbara.</dd>
    <dt>What do you serve?</dt>
    <dd>Matcha lattes, build-your-own matcha, daily pour-overs, iced green and black teas, and house lemonade. Flavors shift with the seasons.</dd>
    <dt>Do you sell vintage clothing?</dt>
    <dd>Yes — carefully curated vintage, imported internationally, sold in the same room as the tea.</dd>
    <dt>Where exactly are you?</dt>
    <dd>State Street at the Victoria/Anapamu corner — Suite C of 1230 State Street, Santa Barbara, CA 93101.</dd>
  </dl>
  {VISIT_CTAS}
</section>

<section class="wrap visit">
  <div class="visit-grid">
    <div>
      <p class="kicker">Find us</p>
      <h2>1230 State Street, Suite C</h2>
      <p>{OPEN_LINE}. On State Street at the Victoria/Anapamu corner, downtown Santa Barbara.</p>
      <p><a class="btn solid" href="{DIRECTIONS_URL}">Get directions</a> <a class="btn ghost" href="/contact">Contact form</a></p>
    </div>
    <div class="map-cell">
      <iframe title="Map showing Second Sips at 1230 State Street Suite C, Santa Barbara" src="{MAP_EMBED_URL}" width="640" height="400" style="border:0" referrerpolicy="no-referrer-when-downgrade"></iframe>
    </div>
  </div>
</section>
""".replace("{OPEN_LEDE}", OPEN_LINE) \
   .replace("{EMAIL_A}", EMAIL) \
   .replace("{HOME_CTAS}", cta_row([("/menu", "See the menu", "solid"), ("/contact", "Visit &amp; contact", "ghost")]).replace("&amp;amp;", "&amp;")) \
   .replace("{VISIT_CTAS}", cta_row([("/contact", "Say hello before you come", "solid")]).replace("&amp;amp;", "&amp;")) \
   .replace("{DIRECTIONS_URL}", DIRECTIONS) \
   .replace("{MAP_EMBED_URL}", MAP_EMBED)

MENU_BODY = """<section class="pagehead">
  <div class="wrap">
    <p class="kicker">The menu</p>
    <h1>Matcha, poured with intention.</h1>
    <p class="lede">A sample of what’s to come — flavors will shift with the seasons. Every drink is sweetened only with natural sugars — raw honey or maple syrup, whisked in at precisely measured ratios for perfection in every cup.</p>
  </div>
</section>

<section class="wrap menu-cols">
  <div class="menu-block">
    <h2>Matcha lattes</h2>
    <dl class="menu-list">
      <dt>Classic Ceremonial</dt><dd>A latte built on a ceremonial grade, whisked to order.</dd>
      <dt>White Rabbit</dt><dd>On the board from opening day.</dd>
      <dt>Earl Grey Matcha</dt><dd>Matcha meets the bergamot.</dd>
      <dt>Build Your Own</dt><dd>Prefer to pick your own matcha? You can — choose the grade and let the bar whisk it.</dd>
    </dl>
  </div>
  <div class="menu-block">
    <h2>Not matcha?</h2>
    <dl class="menu-list">
      <dt>Daily Pour-Overs</dt><dd>A rotating single-origin, pulled fresh all day.</dd>
      <dt>Iced Green &amp; Black Teas</dt><dd>Cold-brewed style, over ice.</dd>
      <dt>House Lemonade</dt><dd>House-made, sweetened the same honest way.</dd>
    </dl>
    <p class="menu-note">Tea, vintage fashion, sustainability, art, and community — the whole room is built around them.</p>
  </div>
</section>

<section class="wrap pair">
  <div class="card">
    <h2>How the matcha comes</h2>
    <p>Grades are chosen cup by cup and whisked in at precisely measured ratios — honey or maple if you want sweetness, nothing if you don’t.</p>
    <p><a href="/matcha">The matcha bar →</a></p>
  </div>
  <div class="card">
    <h2>The vintage rack</h2>
    <p>Carefully curated clothing, imported internationally. Spend $25 or more on vintage for 15% off one drink; $100 or more for $5 off.</p>
    <p><a href="/vintage">The vintage side →</a></p>
  </div>
</section>

<section class="wrap">
  {CTA}
</section>
""".replace("{CTA}", cta_row([("/contact", "Visit Second Sips", "solid")]))

MATCHA_BODY = """<section class="pagehead">
  <div class="wrap">
    <p class="kicker">The matcha bar</p>
    <h1>Specialty matcha in downtown Santa Barbara</h1>
    <p class="lede">Japanese matcha, whisked in at precisely measured ratios — iced or hot, sweetened only with natural sugars like raw honey or maple syrup, and never more than you ask for.</p>
  </div>
</section>

<section class="wrap prose">
  <h2>What you can order</h2>
  <ul class="check">
    <li>Matcha lattes — classic ceremonial, white rabbit, and Earl Grey lead the opening board.</li>
    <li>Build-your-own matcha — choose your own grade and the bar whisks it.</li>
    <li>Daily pour-overs, iced green and black teas, and house lemonade for the non-matcha crew.</li>
    <li>Flavors shift with the seasons — what’s on the board in December won’t be the same list in May.</li>
  </ul>
  <h2>How it’s made</h2>
  <p>The bar’s own words: drinks are “whisked in at precisely measured ratios for perfection in every cup,” and sweetness comes only from raw honey or maple syrup. That means the matcha tastes like the matcha.</p>
  <p class="attrib">Menu and method as published by Second Sips and reported by edhat (November 2026).</p>
  {CTA}
</section>
""".replace("{CTA}", cta_row([("/menu", "Full menu", "solid"), ("/contact", "Visit", "ghost")]))

VINTAGE_BODY = """<section class="pagehead">
  <div class="wrap">
    <p class="kicker">The vintage rack</p>
    <h1>Curated vintage clothing, Santa Barbara</h1>
    <p class="lede">Carefully curated vintage, imported internationally — hung in the same room where your matcha is whisked. One room, two obsessions.</p>
  </div>
</section>

<section class="wrap prose">
  <h2>How the rack is built</h2>
  <ul class="check">
    <li>Curated, not bulk — pieces are chosen for fabric, cut, and provenance.</li>
    <li>Sourced internationally, not from the nearest bin.</li>
    <li>Gathered by a thrifter since age five — the buyer and the tea person are the same person.</li>
  </ul>
  <h2>Vintage buys earn tea</h2>
  <dl class="tiers-inline">
    <dt>$25 or more on vintage</dt><dd>→ 15% off one drink</dd>
    <dt>$100 or more on vintage</dt><dd>→ $5 off one drink</dd>
  </dl>
  <p>The room itself leans on the same values as the rack: Japanese tea, vintage fashion, sustainability, art, and community.</p>
  <p class="attrib">Selection, sourcing, and rewards as published by Second Sips and reported by edhat (November 2026).</p>
  {CTA}
</section>
""".replace("{CTA}", cta_row([("/contact", "Come see the room", "solid"), ("/menu", "Menu", "ghost")]))

ABOUT_BODY = """<section class="pagehead">
  <div class="wrap">
    <p class="kicker">The story</p>
    <h1>Second Sips, and the person behind it</h1>
    <p class="lede">A matcha bar, a vintage rack, and a room meant for slowing down — opening on State Street after two passions spent a lifetime circling each other.</p>
  </div>
</section>

<section class="wrap prose">
  <h2>Trinity</h2>
  <p>Second Sips is Trinity’s project. She moved to Santa Barbara from Washington state earlier in 2026, bringing a habit that started in childhood: she has been thrifting since she was five. Her own words, from her first year here, describe a “passion for style and expression.”</p>
  <p>The shop is where the two halves land together — Japanese tea on one side of the room, curated vintage on the other, and a stated focus on tea, vintage fashion, sustainability, art, and community in between.</p>
  <blockquote>“Grateful to be tired from creating my own ideas and space.”<cite>— Trinity, founder of Second Sips, on Instagram (reported by edhat, November 2026)</cite></blockquote>
  <h2>We’re hiring</h2>
  <p>Second Sips is looking for people with real experience and genuine passion — folks with background in specialty coffee, tea, food, or retail, and people open to learning new things. If you have an eye for vintage or a way of making strangers feel like regulars, tell your story at the counter or by email.</p>
  {CTA}
</section>
""".replace("{CTA}", cta_row([("/contact", "Say hello", "solid")]))

CONTACT_BODY = """<section class="pagehead">
  <div class="wrap">
    <p class="kicker">Visit &amp; contact</p>
    <h1>1230 State Street, Suite C</h1>
    <p class="lede">{OPEN_LINE} — on State Street at the Victoria/Anapamu corner, downtown Santa Barbara, CA 93101.</p>
  </div>
</section>

<section class="wrap visit">
  <div class="visit-grid">
    <div>
      <h2>Find the door</h2>
      <p class="addr">Second Sips<br>1230 State Street, Suite C<br>Santa Barbara, CA 93101</p>
      <p>Email is the quickest way to reach us while the doors are new: <a href="mailto:{EMAIL_A}">{EMAIL_A}</a></p>
      <p><a class="btn solid" href="{DIRECTIONS_URL}">Get directions</a></p>
      <h2>Hours</h2>
      <p>The first hours go up as soon as they’re set — watch this page or ask by email.</p>
    </div>
    <div class="map-cell">
      <iframe title="Map showing Second Sips at 1230 State Street Suite C, Santa Barbara" src="{MAP_EMBED_URL}" width="640" height="400" style="border:0" referrerpolicy="no-referrer-when-downgrade"></iframe>
    </div>
  </div>
</section>

<section class="wrap">
  <h2>Send a note</h2>
  <form class="contact-form" action="/contact" method="post">
    <label for="f-name">Your name</label>
    <input id="f-name" name="name" type="text" maxlength="120" autocomplete="name">
    <label for="f-contact">Email or phone</label>
    <input id="f-contact" name="contact" type="text" maxlength="160" autocomplete="email">
    <label for="f-message">Message</label>
    <textarea id="f-message" name="message" rows="5" maxlength="4000" required></textarea>
    <button class="btn solid" type="submit">Send it</button>
  </form>
</section>
""".replace("{OPEN_LINE}", OPEN_LINE) \
    .replace("{EMAIL_A}", EMAIL) \
    .replace("{DIRECTIONS_URL}", DIRECTIONS) \
    .replace("{MAP_EMBED_URL}", MAP_EMBED)

PRIVACY_BODY = """<section class="pagehead">
  <div class="wrap">
    <p class="kicker">Privacy</p>
    <h1>Privacy Policy — Second Sips</h1>
    <p class="lede">Plain words about what this site does with information. Short, because it’s a small shop.</p>
  </div>
</section>

<section class="wrap prose">
  <h2>What we collect</h2>
  <p>The contact form on this site collects the name, email or phone, and message you type. That note is sent by email to Second Sips so someone can answer you. Nothing else on this site tracks visitors: there are no cookies, no site analytics, and no advertising scripts.</p>
  <p>Map views: the “find us” map on the visit page is embedded from Google Maps. When the map loads, Google may set its own cookies and applies its own privacy policy to that request.</p>
  <h2>Who runs this site</h2>
  <p>This site is maintained for Second Sips, 1230 State Street, Suite C, Santa Barbara, CA 93101. Questions about this policy: <a href="mailto:{EMAIL_A}">{EMAIL_A}</a>.</p>
  <h2>Hosting notes</h2>
  <p>The site is hosted on Railway, which keeps standard server logs (request details such as IP address and browser type) for security and reliability.</p>
  <p class="attrib">Policy effective {DATE_A}. Updates appear on this page.</p>
</section>
""".replace("{EMAIL_A}", EMAIL).replace("{DATE_A}", "December 1, 2026")

THANKS_BODY = """<section class="pagehead">
  <div class="wrap">
    <p class="kicker">Received</p>
    <h1>Thanks — your note is on its way.</h1>
    <p class="lede">If you left an email or phone, we’ll answer there. In the meantime, the menu is a good place to sit.</p>
    {CTA}
  </div>
</section>
""".replace("{CTA}", cta_row([("/menu", "See the menu", "solid"), ("/", "Back to home", "ghost")]))

NOTFOUND_BODY = """<section class="pagehead">
  <div class="wrap">
    <p class="kicker">404</p>
    <h1>This page steeped too long.</h1>
    <p class="lede">Whatever was here isn’t anymore. The good stuff is one tap away.</p>
    {CTA}
  </div>
</section>
""".replace("{CTA}", cta_row([("/", "Home", "solid"), ("/menu", "Menu", "ghost")]))

CSS = """/* Second Sips (Santa Barbara CA) — hand-rolled CSS, no frameworks, no third-party JS.
   Design: tea-room serif × vintage-rack brass on cream; deep matcha green as the only ink weight. */
:root{
  --ink:#1e2a1f; --ink-soft:#41503f; --matcha:#3c6b45; --matcha-deep:#2c5234;
  --paper:#f7f2e5; --paper-2:#efe7d3; --sage:#e3ead6; --line:#d8cfba; --brass:#a4781f;
  --white:#fffdf7; --focus:#7aa582;
  --wrap:1060px; --pad:24px; --r:10px;
}
*{box-sizing:border-box;margin:0;padding:0}
html{scroll-behavior:smooth}
body{font-family:-apple-system,BlinkMacSystemFont,"Helvetica Neue",Arial,sans-serif;background:var(--paper);color:var(--ink);line-height:1.6;font-size:17px;-webkit-font-smoothing:antialiased}
h1,h2,.brand,.tier-num{font-family:Georgia,"Times New Roman",serif;font-weight:700;line-height:1.12;letter-spacing:-0.01em}
h1{font-size:clamp(2.4rem,5.4vw,4.2rem)}
h2{font-size:clamp(1.35rem,2.6vw,1.9rem)}
a{color:var(--matcha-deep);text-decoration-thickness:1px;text-underline-offset:3px}
a:hover{color:var(--brass)}
.skip{position:absolute;left:-9999px}.skip:focus{left:8px;top:8px;background:var(--white);padding:8px 12px;z-index:9}
.wrap{max-width:var(--wrap);margin:0 auto;padding:0 var(--pad)}
.kicker{font-size:.8rem;letter-spacing:.18em;text-transform:uppercase;color:var(--brass);font-weight:700;margin-bottom:14px}

header.site{display:flex;flex-wrap:wrap;align-items:center;justify-content:space-between;gap:14px;padding:18px var(--pad);max-width:var(--wrap);margin:0 auto}
.brand{font-size:1.55rem;color:var(--ink);text-decoration:none;display:flex;flex-direction:column;line-height:1}
.brand-sub{font-family:inherit;font-size:.68rem;letter-spacing:.24em;text-transform:uppercase;color:var(--brass);margin-top:4px}
nav{display:flex;flex-wrap:wrap;gap:4px 8px}
.navlink{padding:8px 11px;text-decoration:none;color:var(--ink-soft);font-size:.95rem;border-radius:999px;border:1px solid transparent}
.navlink:hover{border-color:var(--line);color:var(--ink)}
.navlink.current{border-color:var(--ink);color:var(--ink);background:var(--white)}

.hero{background:linear-gradient(180deg,var(--sage),var(--paper));border-bottom:1px solid var(--line);padding:clamp(64px,10vw,116px) 0 clamp(56px,8vw,96px)}
.hero h1,.pagehead h1{max-width:22ch}
.lede{font-size:1.15rem;color:var(--ink-soft);max-width:62ch;margin-top:20px}
.email-line{margin-top:22px;color:var(--ink-soft)}
.ctas{margin-top:30px;display:flex;flex-wrap:wrap;gap:12px}
.btn{display:inline-block;padding:13px 24px;border-radius:999px;text-decoration:none;font-weight:600;font-size:1rem;border:1.5px solid var(--ink)}
.btn.solid{background:var(--matcha-deep);color:var(--white);border-color:var(--matcha-deep)}
.btn.solid:hover{background:var(--matcha);border-color:var(--matcha);color:var(--white)}
.btn.ghost{background:transparent;color:var(--ink)}
.btn.ghost:hover{background:var(--white);color:var(--ink)}
:focus-visible{outline:3px solid var(--focus);outline-offset:2px}

.values{display:grid;grid-template-columns:repeat(auto-fit,minmax(280px,1fr));gap:20px;padding:clamp(48px,7vw,80px) var(--pad)}
.card{background:var(--white);border:1px solid var(--line);border-radius:var(--r);padding:28px}
.card-kicker{font-size:.72rem;letter-spacing:.16em;text-transform:uppercase;color:var(--brass);font-weight:700;margin-bottom:10px}
.card h2{margin-bottom:12px}
.card p+p,.prose p+p,.prose ul{margin-top:14px}
.prose{padding:clamp(44px,6vw,68px) var(--pad)}
.prose h2{margin-top:34px}
.prose .check{list-style:none;margin-top:14px}
.prose .check li{padding:10px 0 10px 26px;position:relative;border-bottom:1px solid var(--line)}
.prose .check li::before{content:"";position:absolute;left:4px;top:18px;width:9px;height:9px;border-radius:50%;border:2px solid var(--matcha)}
.attrib{font-size:.85rem;color:var(--ink-soft);border-left:3px solid var(--brass);padding-left:12px;margin-top:22px}

.strip{background:var(--ink);color:#f3eddc;margin-top:8px}
.strip-grid{display:grid;grid-template-columns:minmax(280px,1fr) minmax(280px,1fr);gap:34px;align-items:center;padding:clamp(52px,8vw,84px) var(--pad)}
.strip-kicker{font-size:.78rem;letter-spacing:.18em;text-transform:uppercase;color:#d9b45c;font-weight:700;margin-bottom:12px}
.strip h2{color:var(--white)}
.strip-lead{color:#cfd8c2;margin-top:10px}
.strip-tiers{display:grid;gap:14px}
.tier{display:flex;flex-wrap:wrap;align-items:baseline;gap:12px;background:#28372a;border:1px solid #3d4f3f;border-radius:var(--r);padding:20px 22px}
.tier-num{font-size:2rem;color:#d9b45c}
.tier-txt{color:#e9e2cf}

.faq{padding:clamp(52px,8vw,84px) var(--pad)}
dl dt{font-weight:700;margin-top:20px;font-size:1.05rem}
dl dd{margin-top:6px;color:var(--ink-soft);max-width:70ch}

.visit{padding:clamp(44px,7vw,72px) var(--pad)}
.visit-grid{display:grid;grid-template-columns:minmax(280px,1fr) minmax(280px,58%);gap:34px;align-items:start}
.map-cell{min-width:0}
.map-cell iframe{display:block;width:100%;height:400px;border-radius:var(--r);border:1px solid var(--line);background:var(--sage)}
.addr{font-size:1.05rem;margin-bottom:14px}

.pagehead{background:var(--sage);border-bottom:1px solid var(--line);padding:clamp(52px,8vw,88px) 0}
.pagehead .wrap{max-width:var(--wrap)}
.pagehead .lede{margin-top:18px}

.menu-cols{display:grid;grid-template-columns:repeat(auto-fit,minmax(300px,1fr));gap:22px;padding:clamp(44px,6vw,64px) var(--pad)}
.menu-block{background:var(--white);border:1px solid var(--line);border-radius:var(--r);padding:30px}
.menu-block h2{margin-bottom:8px}
.menu-list{margin-top:12px}
.menu-list dt{font-family:Georgia,serif;font-size:1.15rem;font-weight:700;margin-top:18px}
.menu-list dd{color:var(--ink-soft);margin-top:2px}
.menu-note{margin-top:22px;padding-top:16px;border-top:1px dashed var(--line);color:var(--ink-soft);font-size:.95rem}
.pair{display:grid;grid-template-columns:repeat(auto-fit,minmax(300px,1fr));gap:20px;padding:0 var(--pad) 24px}
.tiers-inline{margin-top:16px}
.tiers-inline dt{font-family:Georgia,serif;font-size:1.3rem;color:var(--matcha-deep)}
.tiers-inline dd{margin-top:2px;color:var(--ink-soft)}
blockquote{margin:26px 0 0;padding:22px 26px;background:var(--white);border:1px solid var(--line);border-left:4px solid var(--brass);border-radius:var(--r);font-family:Georgia,serif;font-size:1.25rem;font-style:italic}
blockquote cite{display:block;font-family:-apple-system,BlinkMacSystemFont,"Helvetica Neue",Arial,sans-serif;font-style:normal;font-size:.85rem;color:var(--ink-soft);margin-top:10px}
.cta-solo{padding:0 var(--pad) 40px}

.contact-form{display:grid;gap:8px;max-width:560px;margin-top:18px}
.contact-form label{font-weight:700;margin-top:10px}
.contact-form input,.contact-form textarea{font:inherit;padding:12px 14px;border:1.5px solid var(--line);border-radius:8px;background:var(--white);color:var(--ink);width:100%}
.contact-form textarea{resize:vertical}
.contact-form button{margin-top:18px;justify-self:start}

footer{border-top:1px solid var(--line);background:var(--paper-2);margin-top:clamp(48px,7vw,80px)}
.foot-grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(240px,1fr));gap:28px;padding:44px var(--pad) 24px;max-width:var(--wrap);margin:0 auto}
.foot-name{font-family:Georgia,serif;font-size:1.3rem;font-weight:700}
.foot-tag{color:var(--ink-soft);margin-top:6px}
.foot-open{color:var(--ink-soft);margin-top:10px;font-size:.95rem}
.foot-nap p+p{margin-top:10px}
.foot-links{display:flex;flex-wrap:wrap;gap:10px 18px;align-content:flex-start}
.foot-links a{text-decoration:none;color:var(--ink-soft);font-size:.95rem}
.foot-links a:hover{color:var(--ink);text-decoration:underline}
.footline{max-width:var(--wrap);margin:0 auto;padding:0 var(--pad) 30px;color:var(--ink-soft);font-size:.85rem}

@media (max-width:720px){
  .strip-grid,.visit-grid{grid-template-columns:1fr}
  .map-cell iframe{height:320px}
  header.site{justify-content:center;text-align:center}
  nav{justify-content:center}
}
@media (max-width:420px){
  body{font-size:16px}
  .navlink{padding:7px 10px;font-size:.92rem}
}
"""

SITEMAP_PATHS = ["/", "/menu", "/matcha", "/vintage", "/about", "/contact", "/privacy", "/thanks"]


def main():
    pages = [
        ("/", "Second Sips — Specialty Matcha & Curated Vintage Clothing, Santa Barbara",
         "Specialty matcha lattes, pour-overs, teas, and carefully curated vintage clothing in one room — Second Sips opens December 1, 2026 at 1230 State Street, Suite C, downtown Santa Barbara.",
         HOME_BODY, [FAQ, EVENT, MENU_LD]),
        ("/menu", "Menu — Second Sips | Matcha Lattes, Pour-Overs & Tea, Santa Barbara",
         "Matcha lattes — classic ceremonial, white rabbit, Earl Grey — plus daily pour-overs, iced green and black teas, and house lemonade. Sweetened only with raw honey or maple syrup.",
         MENU_BODY, [MENU_LD]),
        ("/matcha", "Specialty Matcha — Second Sips, Santa Barbara",
         "Japanese matcha whisked to order in downtown Santa Barbara — ceremonial grades, build-your-own matcha, honey or maple only, iced or hot.",
         MATCHA_BODY, [svc("Specialty Matcha Bar", "matcha", "Ceremonial-grade matcha whisked to order, iced or hot, sweetened only with raw honey or maple syrup."), MENU_LD]),
        ("/vintage", "Curated Vintage Clothing — Second Sips, Santa Barbara",
         "Carefully curated vintage clothing, imported internationally, sold in the same room as the tea. Vintage buys earn drink rewards at Second Sips, Santa Barbara.",
         VINTAGE_BODY, [svc("Curated Vintage Clothing", "vintage", "Carefully curated vintage clothing, imported internationally, chosen for fabric, cut, and provenance.")]),
        ("/about", "About Second Sips & Trinity — Matcha & Vintage, Santa Barbara",
         "The story behind Second Sips: a thrifter since age five, a move from Washington state to Santa Barbara, and a room built for tea, vintage fashion, sustainability, art, and community.",
         ABOUT_BODY, []),
        ("/contact", "Visit Second Sips — 1230 State Street, Santa Barbara",
         "Second Sips opens December 1, 2026 at 1230 State Street, Suite C (Victoria/Anapamu), Santa Barbara. Email hello@secondsips.com or send a note.",
         CONTACT_BODY, []),
        ("/privacy", "Privacy — Second Sips, Santa Barbara",
         "How Second Sips handles what little this site collects: contact-form notes, an embedded Google map, and nothing else.",
         PRIVACY_BODY, []),
        ("/404", "Page not found — Second Sips", "This page steeped too long — back to the menu and the matcha.", NOTFOUND_BODY, []),
        ("/thanks", "Thank you — Second Sips", "Your note is on its way to Second Sips, Santa Barbara.", THANKS_BODY, []),
    ]
    os.makedirs(PUB, exist_ok=True)
    for path, title, desc, body, extra in pages:
        form = path == "/contact"
        out = page(path, title, desc, body, extra_ld=extra, form=form)
        fname = ("index" if path == "/" else "404" if path == "/404" else path.strip("/")) + ".html"
        with open(os.path.join(PUB, fname), "w", encoding="utf-8") as f:
            f.write(out)
        print("wrote", fname, len(out), "bytes")

    with open(os.path.join(PUB, "style.css"), "w", encoding="utf-8") as f:
        f.write(CSS)
    print("wrote style.css", len(CSS), "bytes")

    urls = []
    for p in SITEMAP_PATHS:
        urls.append("  <url>\n    <loc>" + ORIGIN + p + "</loc>\n    <changefreq>weekly</changefreq>\n  </url>")
    with open(os.path.join(PUB, "sitemap.xml"), "w", encoding="utf-8") as f:
        f.write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
                + "\n".join(urls) + "\n</urlset>\n")
    print("wrote sitemap.xml", len(SITEMAP_PATHS), "urls")

    with open(os.path.join(PUB, "robots.txt"), "w", encoding="utf-8") as f:
        f.write("User-agent: *\nAllow: /\n\nSitemap: " + ORIGIN + "/sitemap.xml\n")
    print("wrote robots.txt")


if __name__ == "__main__":
    main()
