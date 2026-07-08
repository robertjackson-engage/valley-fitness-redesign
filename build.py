#!/usr/bin/env python3
# VALLEY FITNESS — "The Journey Starts Here!" — static site generator
# 9 clubs + 1 affiliate across California's Central Valley & Central Coast.
import os, time, glob as _glob, re as _re

OUT = os.path.join(os.path.dirname(__file__), "docs")
IMG = "assets/img"
V = str(int(time.time()))
CONTENT = os.path.join(os.path.dirname(__file__), "content")
JOIN = "https://join.valleyfitness.com/"
ANNUAL_NOTE = "Enrollment fee varies by club. A $59 annual fee applies to all memberships."


# ============================================================ CMS engine
def _parse_md(path):
    raw = open(path, encoding="utf-8").read()
    meta, body = {}, raw
    m = _re.match(r"^---\s*\n(.*?)\n---\s*\n?(.*)$", raw, _re.S)
    if m:
        for line in m.group(1).split("\n"):
            if ":" in line:
                k, _, v = line.partition(":")
                meta[k.strip()] = v.strip().strip('"').strip("'")
        body = m.group(2)
    return meta, _md_to_html(body.strip())


def _md_to_html(md):
    md = md.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
    out, lines, i = [], md.split("\n"), 0
    while i < len(lines):
        ln = lines[i]
        if _re.match(r"^\s*[-*]\s+", ln):
            items = []
            while i < len(lines) and _re.match(r"^\s*[-*]\s+", lines[i]):
                items.append("<li>" + _inline(_re.sub(r"^\s*[-*]\s+", "", lines[i])) + "</li>"); i += 1
            out.append("<ul>" + "".join(items) + "</ul>"); continue
        h = _re.match(r"^(#{1,4})\s+(.*)$", ln)
        if h:
            lvl = len(h.group(1)); out.append(f"<h{lvl+1}>{_inline(h.group(2))}</h{lvl+1}>"); i += 1; continue
        if ln.strip() == "":
            i += 1; continue
        para = [ln]; i += 1
        while i < len(lines) and lines[i].strip() and not _re.match(r"^(#{1,4}\s|\s*[-*]\s)", lines[i]):
            para.append(lines[i]); i += 1
        out.append("<p>" + _inline(" ".join(para)) + "</p>")
    return "\n".join(out)


def _inline(t):
    t = _re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", t)
    t = _re.sub(r"(?<!\*)\*([^*]+)\*(?!\*)", r"<em>\1</em>", t)
    t = _re.sub(r"\[([^\]]+)\]\(([^)]+)\)", r'<a href="\2">\1</a>', t)
    return t


def load_collection(folder):
    items = []
    for p in _glob.glob(os.path.join(CONTENT, folder, "*.md")):
        meta, body = _parse_md(p)
        meta["_slug"] = os.path.splitext(os.path.basename(p))[0]
        meta["_body"] = body
        items.append(meta)
    items.sort(key=lambda m: m.get("date", ""), reverse=True)
    return items


def cms_img(path):
    return (path or "").lstrip("/") or f"{IMG}/gym-floor.jpg"


def cms_link(path):
    p = (path or "#").strip()
    if p.startswith(("http", "#", "mailto:", "tel:")):
        return p
    return p.lstrip("/") or "#"


def fmt_date(d):
    months = ["", "Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
    m = _re.match(r"(\d{4})-(\d{2})-(\d{2})", d or "")
    return f"{months[int(m.group(2))]} {int(m.group(3))}, {m.group(1)}" if m else (d or "")


# ============================================================ locations data
HOURS_A = "Mon–Thu 5am–11pm · Fri 5am–9pm · Sat–Sun 7am–7pm"
HOURS_B = "Mon–Thu 4am–11pm · Fri 4am–9pm · Sat–Sun 7am–7pm"
LOCATIONS = [
    dict(slug="atwater", label="Atwater", addr="1085 Bellevue Rd, Atwater, CA 95301",
         phone="(209) 635-5440", tel="2096355440", hours=HOURS_A, pt="Coming soon",
         classes="Valley Strong Bootcamp (6–7a · 9:30–10:30a · 6–7p · 7–8p) and monthly Community Workout events.",
         mgr="Elizabeth G.", mgr_img="mgr-atwater.jpg", closed=False, ig="valleyfitness.atwater", img="hero-1.webp"),
    dict(slug="atascadero", label="Atascadero", addr="8665 El Camino Real, Atascadero, CA 93422",
         phone="(805) 538-2820", tel="8055382820", hours=HOURS_B, pt="Available",
         classes="Bootcamp, Dance Fitness, Yoga, Zumba and Silver Sneakers.",
         mgr="Monica R.", mgr_img="mgr-atascadero.png", closed=False, ig="valleyfitness.atascadero", img="hero-2.webp"),
    dict(slug="fresno-ashlan", label="Fresno · Ashlan &amp; Cedar", addr="4175 Ashlan Ave, Fresno, CA 93726",
         phone="(559) 369-2469", tel="5593692469", hours=HOURS_A, pt="Available",
         classes="Valley Strong Bootcamp (6–7a · 8–9a · 5:30–6:30p · 6:30–7:30p). Group X coming soon.",
         mgr="Yulisa A.", mgr_img="mgr-ashlan.png", closed=False, ig="valleyfitness.ashlan", img="gym-floor.jpg"),
    dict(slug="fresno-herndon", label="Fresno · Herndon &amp; First", addr="6735 N. First St, Fresno, CA 93710",
         phone="(559) 500-1344", tel="5595001344", hours=HOURS_A, pt="Available",
         classes="Valley Strong Bootcamp daily. Group X classes coming soon.",
         mgr="Jason T.", mgr_img="mgr-herndon.jpg", closed=False, ig="valleyfitness.herndon", img="machines.jpg"),
    dict(slug="fresno-maroa", label="Fresno · Shields &amp; Maroa", addr="3003 N. Maroa Ave, Fresno, CA 93704",
         phone="(559) 369-2486", tel="5593692486", hours=HOURS_A, pt="Coming soon",
         classes="Bootcamp, Zumba, Yoga, Body Sculpt, Circle 30, Silver Sneakers and Community Zumba Day.",
         mgr="Kelly P.", mgr_img="mgr-maroa.jpg", closed=True, ig="valleyfitness.maroa", img="bootcamp-2.jpg"),
    dict(slug="gilroy", label="Gilroy", addr="8540 Church St, Gilroy, CA 95020",
         phone="(408) 663-5230", tel="4086635230", hours=HOURS_A, pt="Coming soon",
         classes="Valley Strong Bootcamp and Zumba.",
         mgr="Priscilla B.", mgr_img=None, closed=False, ig="valleyfitness.gilroy", img="class-energy.jpg"),
    dict(slug="madera", label="Madera", addr="2330 W. Cleveland Ave, Madera, CA 93637",
         phone="(559) 675-9970", tel="5596759970",
         hours="Open 24/7 · staffed Mon–Thu 8am–2pm &amp; 3–8pm · Fri 8am–1pm &amp; 1:30–5:30pm · Sat 8am–12pm &amp; 3–7pm · Sun 12–4pm",
         pt="Coming soon", classes="Valley Strong Bootcamp. Group X classes coming soon.",
         mgr="Raymond C.", mgr_img="mgr-madera.png", closed=False, ig="valleyfitness.madera", img="hiit-1.jpg"),
    dict(slug="selma", label="Selma", addr="2851 Whitson St, Selma, CA 93662",
         phone="(559) 691-4370", tel="5596914370", hours=HOURS_B, pt="Coming soon",
         classes="Bootcamp, Zumba, Zumba Gold, Silver Sneakers and Silver Sneakers Circuit.",
         mgr="Ana", mgr_img="mgr-selma.png", closed=False, ig="valleyfitness.selma", img="hiit-2.jpg"),
    dict(slug="visalia", label="Visalia", addr="4207 W. Noble Ave, Visalia, CA 93227",
         phone="(559) 205-2555", tel="5592052555", hours=HOURS_B, pt="Coming soon",
         classes="Valley Strong Bootcamp. Group X classes coming soon.",
         mgr="Kelli D.", mgr_img="mgr-visalia.png", closed=False, ig=None, img="bootcamp-3.jpg"),
]
FTW = dict(label="Fort Washington Fitness", addr="Friant &amp; Fort Washington Rd, Fresno, CA",
           phone="(559) 434-0700", url="https://fortwashingtonfitness.com")


# ============================================================ brand + chrome
def brand_logo(cls="", footer=False):
    src = f"{IMG}/vf-logo-stacked.svg" if footer else f"{IMG}/vf-logo-white.svg"
    return f'<span class="brand__lockup {cls}"><img class="brand__logo" src="{src}" alt="Valley Fitness"></span>'


NAV = [
    ("Locations", "locations.html"),
    ("Memberships", "memberships.html"),
    ("Bootcamp", "bootcamp.html"),
    ("Group X", "group-x.html"),
    ("Free Pass", "free-pass.html"),
]

MENU = [
    ("Home", "index.html"),
    ("Join Now", JOIN),
    ("Find a Location", "locations.html"),
    ("Memberships", "memberships.html"),
    ("Lifestyle Membership", "lifestyle-membership.html"),
    ("Valley Strong Bootcamp", "bootcamp.html"),
    ("Group X Classes", "group-x.html"),
    ("Personal Training", "personal-training.html"),
    ("Silver Sneakers", "silver-sneakers.html"),
    ("Free 7-Day VIP Pass", "free-pass.html"),
    ("Class Calendars", "calendars.html"),
    ("Meet the Managers", "managers.html"),
    ("FAQ", "faq.html"),
    ("Careers", "careers.html"),
    ("Blog", "blog.html"),
    ("Contact", "contact.html"),
]


def head(title, desc):
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>{title}</title>
<meta name="description" content="{desc}">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Oswald:wght@300;400;500;600;700&family=Raleway:ital,wght@0,300;0,400;0,500;0,600;0,700;1,400&family=Instrument+Serif:ital@0;1&display=swap" rel="stylesheet">
<link rel="icon" type="image/svg+xml" href="{IMG}/vf-mark.svg">
<link rel="stylesheet" href="assets/css/main.css?v={V}">
<script>(function(){{try{{
  if(sessionStorage.getItem("vf-intro"))document.documentElement.classList.add("no-preloader");
  var v=localStorage.getItem("vf-view");
  document.documentElement.setAttribute("data-view", v==="member"?"member":"guest");
  if(v||sessionStorage.getItem("vf-view-skip"))document.documentElement.classList.add("has-view");
}}catch(e){{}}}})();</script>
</head>
<body>
<div class="preloader" aria-hidden="true">
  <div class="preloader__mark"><img class="brand__logo" src="{IMG}/vf-logo-stacked.svg" alt="Valley Fitness"></div>
  <div class="preloader__sub">The Journey Starts Here</div>
  <div class="preloader__bar"><i></i></div>
  <div class="preloader__count">0</div>
</div>
"""


def header_html(active=""):
    AC = ' class="is-active"'
    links = "".join(f'<a href="{h}"{AC if h==active else ""}>{l}</a>' for l, h in NAV)
    menu_links = "".join(
        (f'<a href="{h}" target="_blank" rel="noopener"><span class="idx">{i:02d}</span>{l}</a>' if h.startswith("http")
         else f'<a href="{h}"><span class="idx">{i:02d}</span>{l}</a>')
        for i, (l, h) in enumerate(MENU, 1))
    return f"""
<header class="site-header">
  <div class="site-header__inner">
    <a class="brand" href="index.html" aria-label="Valley Fitness — home">{brand_logo()}</a>
    <nav class="nav-desktop" aria-label="Primary">{links}</nav>
    <div class="header-cta">
      <div class="view-toggle" role="group" aria-label="View site as">
        <button type="button" data-view-set="guest">New Here</button>
        <button type="button" data-view-set="member">Member</button>
      </div>
      <a class="btn btn--sm only-guest header-pricing" href="free-pass.html">Free Pass</a>
      <a class="btn btn--solid btn--sm" href="{JOIN}" target="_blank" rel="noopener">Join Now</a>
      <button class="menu-toggle" aria-expanded="false" aria-label="Open menu">
        <span>Menu</span><span class="menu-toggle__icon"><i></i><i></i></span>
      </button>
    </div>
  </div>
</header>
<div class="menu-overlay" role="dialog" aria-label="Site menu">
  <div class="menu-overlay__grid">
    <nav class="menu-list" aria-label="All pages">{menu_links}</nav>
    <aside class="menu-side">
      <div class="menu-side__pass">
        <p>More than a gym — <em>a community.</em></p>
        <a class="btn btn--solid btn--sm" href="free-pass.html">Get a Free Pass <span class="arr">→</span></a>
      </div>
      <div class="menu-side__group">
        <h6>Start Here</h6>
        <a href="locations.html">Find a Location</a>
        <a href="memberships.html">Memberships from $24.99</a>
        <a href="{JOIN}" target="_blank" rel="noopener">Join Online</a>
      </div>
      <div class="menu-side__group">
        <h6>Members</h6>
        <a href="calendars.html">Class Calendars</a>
        <a href="contact.html#member-services">Freeze or Cancel</a>
      </div>
    </aside>
  </div>
</div>
<main id="mainContent">
"""


def footer_html():
    loc_links = "".join(f'<a href="{l["slug"]}.html">{l["label"]}</a>' for l in LOCATIONS[:6])
    return f"""
</main>
<footer class="site-footer">
  <div class="wrap">
    <div class="site-footer__top">
      <div class="site-footer__brand">
        <a class="brand brand--footer" href="index.html">{brand_logo(footer=True)}</a>
        <p>Where fitness is life. Ten clubs across California's Central Valley and Central Coast — community, coaching, group classes and results, from $24.99 a month.</p>
        <div class="socials">
          <a href="https://www.instagram.com/valleyfitness.atwater" aria-label="Instagram" target="_blank" rel="noopener">IG</a>
          <a href="https://www.facebook.com/valleyfitnessgilroy" aria-label="Facebook" target="_blank" rel="noopener">FB</a>
        </div>
        <p class="form-note" style="margin-top:12px">Every club has its own Instagram &amp; Facebook — find yours on its location page.</p>
      </div>
      <div>
        <h5>Clubs</h5>
        <div class="site-footer__links">
          {loc_links}
          <a href="locations.html">All 10 locations →</a>
        </div>
      </div>
      <div>
        <h5>Train</h5>
        <div class="site-footer__links">
          <a href="bootcamp.html">Valley Strong Bootcamp</a>
          <a href="group-x.html">Group X Classes</a>
          <a href="personal-training.html">Personal Training</a>
          <a href="silver-sneakers.html">Silver Sneakers</a>
          <a href="calendars.html">Class Calendars</a>
          <a href="careers.html">Careers</a>
        </div>
      </div>
      <div class="site-footer__contact">
        <h5>Start Today</h5>
        <a href="{JOIN}" target="_blank" rel="noopener">Join online — it's easy</a>
        <a href="free-pass.html">Free 7-day VIP pass</a>
        <a href="locations.html">Find your club</a>
        <form class="news-form" data-demo>
          <input type="email" placeholder="Join our newsletter" aria-label="Email address" required>
          <button type="submit">Join</button>
        </form>
      </div>
    </div>
  </div>
  <div class="site-footer__mega" aria-hidden="true">THE JOURNEY</div>
  <div class="wrap">
    <div class="site-footer__bottom">
      <span>©2026 Valley Fitness · Central Valley &amp; Central Coast, California · {ANNUAL_NOTE}</span>
      <div class="legal">
        <a href="contact.html">Contact</a>
        <a href="faq.html">FAQ</a>
        <a href="privacy.html">Privacy</a>
        <a href="terms.html">Terms</a>
      </div>
    </div>
  </div>
</footer>
<script src="assets/js/main.js?v={V}"></script>
<script src="assets/js/chat-config.js?v={V}"></script>
<script src="assets/js/chat.js?v={V}" defer></script>
</body>
</html>
"""


# ============================================================ section helpers
def hero(kicker, lines, sub="", img=None, video=None, poster=None, crumb=None, actions=None, meta=None, page=False):
    lns = "".join(f'<span class="ln"><span style="transition-delay:{0.12+i*0.09:.2f}s">{ln}</span></span>' for i, ln in enumerate(lines))
    media = (f'<video src="{video}" poster="{poster or ""}" autoplay muted loop playsinline></video>' if video
             else (f'<img src="{img}" alt="" fetchpriority="high">' if img else ""))
    acts = ""
    if actions:
        acts = '<div class="hero__actions">'
        for a in actions:
            extra = (" " + a[3]) if len(a) > 3 else ""
            cls = ("btn btn--solid" if a[2] else "btn") + extra
            tgt = ' target="_blank" rel="noopener"' if a[1].startswith("http") else ""
            acts += f'<a class="{cls}" href="{a[1]}"{tgt}>{a[0]} <span class="arr">→</span></a>'
        acts += "</div>"
    crumb_html = f'<div class="hero__crumb"><div><a href="index.html">Home</a> &nbsp;/&nbsp; {crumb}</div></div>' if crumb else ""
    meta_html = ('<div class="hero__meta">' + "".join(f"<span>{m}</span>" for m in meta) + "</div>") if meta else ""
    sub_html = f'<p class="hero__sub">{sub}</p>' if sub else ""
    return f"""
<section class="hero{' hero--page' if page else ''}">
  <div class="hero__media">{media}</div>
  {crumb_html}
  <div class="hero__inner">
    <p class="hero__kicker">{kicker}</p>
    <h1 class="hero__title">{lns}</h1>
    {sub_html}{acts}
  </div>
  {meta_html}
  <div class="hero__scroll" aria-hidden="true"></div>
</section>
"""


def marquee(words, accent=False, ghost=False):
    cls = "marquee" + (" marquee--accent" if accent else "") + (" marquee--ghost" if ghost else "")
    seg = "".join(f"<span>{w} <i>●</i></span>" for w in words)
    return f'\n<div class="{cls}" aria-hidden="true"><div class="marquee__track">{seg}</div><div class="marquee__track">{seg}</div></div>\n'


def stats_band(items, light=False):
    cells = "".join(f"""
      <div class="stat"><div class="stat__num"><span data-count="{n}">0</span><span class="sfx">{s}</span></div>
      <div class="stat__label">{l}</div></div>""" for n, s, l in items)
    return f'\n<section class="section--flush{" section--light" if light else ""}"><div class="stats"><div class="wrap" style="padding:0"><div class="stats__grid">{cells}</div></div></div></section>\n'


def split(eyebrow, num, title, paras, img, alt, rev=False, cta=None, tag=None, light=False, wide=False):
    body = "".join(f'<p class="body-copy">{p}</p>' for p in paras)
    cta_html = f'<div class="split__cta"><a class="inline-link" href="{cta[1]}">{cta[0]} →</a></div>' if cta else ""
    tag_html = f'<span class="tag">{tag}</span>' if tag else ""
    return f"""
<section class="section{' section--light' if light else ''}">
  <div class="wrap"><div class="split{' split--rev' if rev else ''}">
    <div class="split__media{' split__media--wide' if wide else ''} reveal-img"><img src="{img}" alt="{alt}" loading="lazy">{tag_html}</div>
    <div class="split__body">
      <p class="eyebrow"><span class="num">{num}</span> {eyebrow}</p>
      <h2 class="h-display" style="font-size:clamp(30px,3.8vw,58px)">{title}</h2>
      <div class="reveal">{body}{cta_html}</div>
    </div>
  </div></div>
</section>
"""


def cta_band(title_html, text, img, primary=("Get a Free Pass", "free-pass.html"), secondary=("Find a Location", "locations.html")):
    sec = ""
    if secondary:
        tgt = ' target="_blank" rel="noopener"' if secondary[1].startswith("http") else ""
        sec = f'<a class="btn" href="{secondary[1]}"{tgt}>{secondary[0]} <span class="arr">→</span></a>'
    tgtp = ' target="_blank" rel="noopener"' if primary[1].startswith("http") else ""
    return f"""
<section class="cta-band">
  <div class="cta-band__media"><img src="{img}" alt="" loading="lazy"></div>
  <div class="wrap">
    <h2 class="reveal">{title_html}</h2><p class="reveal">{text}</p>
    <div class="hero__actions reveal"><a class="btn btn--solid" href="{primary[1]}"{tgtp}>{primary[0]} <span class="arr">→</span></a>{sec}</div>
  </div>
</section>
"""


def form_section(sec_id, num, eyebrow, title_html, text, btn, light=True, extra="",
                 interests=("Strength / Gaining Muscle", "Weight Loss", "Reduce Stress / Mental Health", "Improved Physical Health", "Rather Not Say")):
    fields = [("text", "first", "First name"), ("text", "last", "Last name"), ("email", "email", "Email address"), ("tel", "phone", "Phone")]
    f_html = "".join(f'<div class="field"><input type="{t}" name="{n}" id="{sec_id}-{n}" placeholder=" " required><label for="{sec_id}-{n}">{l}</label></div>' for t, n, l in fields)
    locs = "".join(f"<option>{l['label']}</option>" for l in LOCATIONS if not l["closed"])
    opts = "".join(f"<option>{o}</option>" for o in interests)
    return f"""
<section class="section{' section--light' if light else ''}" id="{sec_id}">
  <div class="wrap"><div class="intro-grid">
    <div>
      <p class="eyebrow"><span class="num">{num}</span> {eyebrow}</p>
      <h2 class="h-display reveal" style="font-size:clamp(34px,4.6vw,72px)">{title_html}</h2>
      <p class="lede reveal" style="margin-top:28px">{text}</p>{extra}
    </div>
    <div class="intro-grid__right reveal"><form class="form-grid" data-demo>{f_html}
      <div class="field field--full"><select name="location" id="{sec_id}-loc" aria-label="Choose your club"><option value="">&nbsp;</option>{locs}</select><label for="{sec_id}-loc">Choose your club</label></div>
      <div class="field field--full"><select name="goal" id="{sec_id}-goal" aria-label="Your gym goal"><option value="">&nbsp;</option>{opts}</select><label for="{sec_id}-goal">Your gym goal</label></div>
      <button class="btn btn--dark field--full" type="submit" style="justify-content:center">{btn} <span class="arr">→</span></button>
    </form><p class="form-note">We'll text or email your pass. Local residents 18+ with photo ID; some restrictions apply. Reply STOP to opt out at any time.</p></div>
  </div></div>
</section>
"""


def accordion(items, open_first=True):
    out = '<div class="acc reveal">'
    for i, (q, a) in enumerate(items):
        op = open_first and i == 0
        op_cls = " is-open" if op else ""
        op_style = ' style="max-height:1000px"' if op else ""
        out += f'<div class="acc__item{op_cls}"><button class="acc__head" aria-expanded="{str(op).lower()}"><h3>{q}</h3><span class="acc__icon"></span></button><div class="acc__body"{op_style}><div class="acc__body-inner">{a}</div></div></div>'
    return out + "</div>"


def card_grid(items):
    cards = ""
    for i, (label, slug, im) in enumerate(items, 1):
        cards += (f'<a class="card" href="{slug}"><div class="card__media"><img src="{IMG}/{im}" alt="{label}" loading="lazy">'
                  f'<span class="card__num">{i:02d}</span><div class="card__label"><h3>{label}</h3><span class="go">Explore →</span></div></div></a>')
    return cards


def rows(items):
    out = '<div class="rows reveal">'
    for i, (t, d) in enumerate(items, 1):
        out += (f'<div class="row-item"><span class="row-item__idx">{i:02d}</span><span class="row-item__title">{t}</span>'
                f'<span class="row-item__desc">{d}</span><span class="row-item__arrow">→</span></div>')
    return out + "</div>"


def page(filename, title, desc, active, body):
    with open(os.path.join(OUT, filename), "w") as f:
        f.write(head(title, desc) + header_html(active) + body + footer_html())
    print("built", filename)


def page_sub(filename, title, desc, body):
    html = head(title, desc) + header_html("blog.html") + body + footer_html()
    html = _re.sub(r'(href|src)="/(?!/)', r'\1="../', html)
    html = _re.sub(r'(href|src)="assets/', r'\1="../assets/', html)
    html = _re.sub(r'(href)="([a-z0-9-]+\.html)(#[^"]*)?"', r'\1="../\2\3"', html)
    os.makedirs(os.path.join(OUT, "blog"), exist_ok=True)
    with open(os.path.join(OUT, filename), "w") as f:
        f.write(html)
    print("built", filename)


# ============================================================ shared blocks
view_chooser = f"""
<div class="view-chooser" role="dialog" aria-label="Choose your experience">
  <button class="vc-skip" type="button">Just browsing →</button>
  <div class="view-chooser__head"><span class="kicker">Welcome to Valley Fitness</span><h2>Where does your journey start?</h2></div>
  <div class="view-chooser__panels">
    <button class="vc-panel" type="button" data-choose="guest"><img src="{IMG}/gym-floor.jpg" alt="">
      <div class="vc-panel__body"><span class="vc-panel__kicker">First time here?</span><h3>I'm <span class="serif">new</span></h3><p>See the clubs, the classes and the memberships — and grab a free 7-day VIP pass.</p><span class="go">Show me around →</span></div></button>
    <button class="vc-panel" type="button" data-choose="member"><img src="{IMG}/bootcamp-1.jpg" alt="">
      <div class="vc-panel__body"><span class="vc-panel__kicker">Welcome back</span><h3>I'm a <span class="serif">member</span></h3><p>Class calendars, your club's schedule, and member services.</p><span class="go">Take me in →</span></div></button>
  </div>
</div>
"""

member_strip = f"""
<div class="member-strip only-member"><div class="wrap">
  <span class="hello">Welcome back.</span>
  <a href="calendars.html">Class Calendars</a>
  <a href="bootcamp.html">Bootcamp</a>
  <a href="locations.html">My Club</a>
  <a href="contact.html#member-services">Freeze / Cancel</a>
  <a href="{JOIN}" target="_blank" rel="noopener">Manage Membership</a>
</div></div>
"""

PILLARS = [
    ("Community", "More than a gym — a crew that shows up for each other, club events, and a Make-A-Wish heart."),
    ("Coaching", "Certified trainers and instructors who meet you at your level and move you forward."),
    ("Group Classes", "Valley Strong Bootcamp, Zumba, yoga, Silver Sneakers and more, all week long."),
    ("Results", "Monthly challenges, results tracking and the Trainerize app keep progress honest."),
]

# CMS content
EVENTS = load_collection("events")
POSTS = load_collection("blog")


def blog_index_body():
    if not POSTS:
        cards = '<p class="body-copy">No posts yet — check back soon.</p>'
    else:
        cards = ""
        for p in POSTS:
            num = f'<span class="card__num">{fmt_date(p.get("date"))} · {p.get("author","")}</span>'
            cards += (f'<a class="card" href="blog/{p["_slug"]}.html"><div class="card__media card__media--wide">'
                      f'<img src="{cms_img(p.get("image"))}" alt="{p.get("title","")}" loading="lazy">{num}'
                      f'<div class="card__label"><h3>{p.get("title","")}</h3></div></div>'
                      f'<div class="card__below"><p>{p.get("excerpt","")}</p></div></a>')
    return hero(
        "Health &amp; Wellness Blog", ["Fuel for the", '<span class="serif">journey.</span>'],
        "Training, HIIT, nutrition and healthy-habit guidance from the Valley Fitness team.",
        img=f"{IMG}/hiit-1.jpg", crumb="Blog",
        actions=[("Get a Free Pass", "free-pass.html", True)], page=True,
    ) + f"""
<section class="section"><div class="wrap">
  <div class="cards-head"><div><p class="eyebrow"><span class="num">01</span> Latest posts</p><h2 class="h-display reveal" style="font-size:clamp(34px,4.6vw,72px)">On the <span class="serif">blog</span></h2></div></div>
  <div class="card-grid" data-stagger>{cards}</div>
</div></section>
""" + cta_band('The journey starts <span class="serif">here.</span>', "Grab a free 7-day VIP pass and see what Valley Fitness is all about.", f"{IMG}/gym-floor.jpg")


def blog_post_body(p):
    others = "".join(
        f'<a class="row-item" href="../blog/{o["_slug"]}.html"><span class="row-item__idx">→</span>'
        f'<span class="row-item__title">{o.get("title","")}</span>'
        f'<span class="row-item__desc">{o.get("excerpt","")}</span><span class="row-item__arrow">→</span></a>'
        for o in POSTS if o["_slug"] != p["_slug"])[:3] if len(POSTS) > 1 else ""
    more = f"""
<section class="section section--light"><div class="wrap">
  <div class="cards-head"><div><p class="eyebrow"><span class="num">02</span> Keep reading</p><h2 class="h-display reveal" style="font-size:clamp(30px,3.4vw,52px)">More from <span class="serif">the blog</span></h2></div>
  <a class="inline-link reveal" href="../blog.html">All posts →</a></div><div class="rows reveal">{others}</div>
</div></section>""" if others else ""
    return f"""
<section class="hero hero--page hero--post">
  <div class="hero__media"><img src="../{cms_img(p.get('image'))}" alt=""></div>
  <div class="hero__crumb"><div><a href="../index.html">Home</a> &nbsp;/&nbsp; <a href="../blog.html">Blog</a></div></div>
  <div class="hero__inner">
    <p class="hero__kicker">{fmt_date(p.get('date'))} &nbsp;·&nbsp; {p.get('author','Valley Fitness')}</p>
    <h1 class="hero__title"><span class="ln"><span style="transition-delay:.12s">{p.get('title','')}</span></span></h1>
  </div>
  <div class="hero__scroll" aria-hidden="true"></div>
</section>
<section class="section section--tight"><div class="wrap" style="max-width:760px">
  <div class="post-body reveal">{p['_body']}</div>
  <div class="reveal" style="margin-top:40px"><a class="btn btn--solid" href="../blog.html">← Back to the blog</a></div>
</div></section>
{more}
""" + cta_band('Where fitness is <span class="serif">life.</span>', "Come see why the Central Valley trains with us — your first 7 days are free.", f"../{IMG}/bootcamp-1.jpg")


# ============================================================ HOME
home_body = view_chooser + hero(
    "Central Valley &amp; Central Coast · 10 Clubs",
    ["The journey", 'starts <span class="serif">here.</span>'],
    "Welcome to Valley Fitness — where fitness is life. We're not just a gym; we're a thriving community dedicated to helping you reach your goals, from your first workout to your strongest year. Memberships from $24.99 a month, no contracts.",
    img=f"{IMG}/hero-1.webp",
    actions=[
        ("Get a Free 7-Day Pass", "free-pass.html", True, "only-guest"),
        ("Find a Location", "locations.html", False, "only-guest"),
        ("Class Calendars", "calendars.html", True, "only-member"),
        ("Manage Membership", JOIN, False, "only-member"),
    ],
    meta=["From $24.99/mo · month-to-month", "10 clubs, one community", "Free 7-day VIP pass"],
) + member_strip + marquee([
    "Valley Strong Bootcamp", "Group X", "Zumba", "Yoga", "Silver Sneakers", "Free Weights",
    "Cardio Theatre", "Hydro-Massage", "30-Minute Circuit", "Personal Training",
]) + f"""
<section class="section">
  <div class="wrap"><div class="intro-grid">
    <div><p class="eyebrow"><span class="num">01</span> Where fitness is life</p>
      <h2 class="h-display reveal">More than a gym — a <span class="serif">community</span></h2></div>
    <div class="intro-grid__right">
      <p class="lede reveal">Whether you're brand new to fitness or a seasoned athlete, Valley Fitness is a clean, friendly, all-levels home for your training — with ten clubs across the Central Valley and Central Coast.</p>
      <p class="body-copy reveal">Every club brings the same promise: real coaching, high-energy classes, honest month-to-month pricing, and a community that shows up. That's the Valley way.</p>
      <div class="reveal"><a class="inline-link" href="locations.html">Find your club →</a></div>
    </div>
  </div></div>
</section>
""" + f"""
<section class="section section--tight"><div class="wrap">
  <div class="cards-head"><div><p class="eyebrow"><span class="num">02</span> The four pillars</p>
    <h2 class="h-display reveal" style="font-size:clamp(34px,4.6vw,72px)">Why the Valley trains <span class="serif">here</span></h2></div></div>
  <div class="pillars" data-stagger>{''.join(f'<div class="pillar"><span class="pillar__num">{i:02d}</span><h3>{n}</h3><p>{d}</p></div>' for i,(n,d) in enumerate(PILLARS,1))}</div>
</div></section>
""" + stats_band([
    (10, "", "Clubs across California"),
    (24, "", "Dollars a month, Basic"),
    (900, "", "Calories an hour in Bootcamp"),
    (7, "", "Free VIP-pass days"),
]) + split(
    "New: Lifestyle Membership", "03", 'Every club. Every class. <span class="serif">Everything.</span>',
    ["Achieve results and elevate your fitness experience with our new Lifestyle Membership — a comprehensive package that goes beyond the ordinary.",
     "Unlimited use of ALL locations, unlimited Valley Strong Bootcamp, Group X classes, unlimited massage chairs, monthly challenges and results tracking, plus full access to the Trainerize app and our online workout library."],
    f"{IMG}/class-energy.jpg", "Lifestyle Membership", cta=("More about Lifestyle", "lifestyle-membership.html"), tag="All 10 clubs"
) + split(
    "Valley Strong Bootcamp", "04", 'Burn up to 900 calories an <span class="serif">hour</span>',
    ["Ready to take things to the next level? Burn fat and build lean muscle with a Valley Strong Bootcamp membership — one-hour, instructor-led HIIT with timed, high-energy intervals and short recoveries.",
     "Mobility, conditioning, strength and core, for every skill level — plus monthly challenges, prizes and team goals that keep it fun."],
    f"{IMG}/bootcamp-1.jpg", "Valley Strong Bootcamp", rev=True, cta=("Explore Bootcamp", "bootcamp.html"), tag="Group HIIT"
) + split(
    "Community heart", "05", 'Training with a <span class="serif">purpose</span>',
    ["We're proud sponsors of Make-A-Wish Central Valley. Learn about Kamora's story and help us raise $20,000 to grant wishes for local kids.",
     "It's part of who we are: clubs run by local managers, per-club communities on social, and events that bring the whole Valley together."],
    f"{IMG}/bootcamp-2.jpg", "Make-A-Wish Central Valley", cta=("Meet your club's manager", "managers.html"), tag="Make-A-Wish partner"
) + f"""
<section class="section section--light"><div class="wrap">
  <div class="cards-head"><div><p class="eyebrow"><span class="num">06</span> What's on</p>
    <h2 class="h-display reveal" style="font-size:clamp(34px,4.6vw,72px)">Happening at the <span class="serif">clubs</span></h2></div>
  <a class="inline-link reveal" href="blog.html">View the blog →</a></div>
  <div class="card-grid" data-stagger>
    {''.join(f'<a class="card" href="{cms_link(e.get("link","blog.html"))}"><div class="card__media card__media--wide"><img src="{cms_img(e.get("image"))}" alt="{e.get("title","")}" loading="lazy"><div class="card__label"><h3>{e.get("title","")}</h3></div></div><div class="card__below"><p>{e.get("_body","")[3:-4][:130]}</p></div></a>' for e in EVENTS[:3]) or '<p class="body-copy">Club events and challenges are posted monthly — check back soon.</p>'}
  </div>
</div></section>
""" + cta_band(
    'Your first week is <span class="serif">free.</span>',
    "Full access for 7 days — cardio, circuit, free weights, Group X, Hydromassage and Bootcamp. See what Valley Fitness is all about.",
    f"{IMG}/vip-pass.jpg"
)


# ============================================================ LOCATIONS INDEX
def _loc_cards():
    cards = ""
    for i, l in enumerate(LOCATIONS, 1):
        badge = '<span class="tag" style="position:absolute;top:14px;left:14px;z-index:2">Temporarily closed — fire repairs</span>' if l["closed"] else ""
        cards += (f'<a class="card" href="{l["slug"]}.html"><div class="card__media">{badge}<img src="{IMG}/{l["img"]}" alt="Valley Fitness {l["label"]}" loading="lazy">'
                  f'<span class="card__num">{i:02d}</span><div class="card__label"><h3>{l["label"]}</h3><span class="go">{l["phone"]} →</span></div></div></a>')
    cards += (f'<a class="card" href="{FTW["url"]}" target="_blank" rel="noopener"><div class="card__media"><img src="{IMG}/machines.jpg" alt="{FTW["label"]}" loading="lazy">'
              f'<span class="card__num">10</span><div class="card__label"><h3>{FTW["label"]}</h3><span class="go">Affiliate club — visit site ↗</span></div></div></a>')
    return cards


locations_body = hero(
    "Find a Club Near You", ["Ten clubs,", 'one <span class="serif">community.</span>'],
    "Valley Fitness clubs across the Central Valley and Central Coast — plus our Fresno affiliate, Fort Washington Fitness. Every club is month-to-month, no contracts.",
    img=f"{IMG}/hero-2.webp", crumb="Locations",
    actions=[("Get a Free Pass", "free-pass.html", True), ("Join Online", JOIN, False)],
    meta=["Central Valley &amp; Central Coast", "Month-to-month", "From $24.99/mo"], page=True,
) + f"""
<section class="section"><div class="wrap">
  <div class="cards-head"><div><p class="eyebrow"><span class="num">01</span> The clubs</p><h2 class="h-display reveal" style="font-size:clamp(34px,4.6vw,72px)">Choose your <span class="serif">home gym</span></h2></div></div>
  <div class="card-grid" data-stagger>{_loc_cards()}</div>
  <p class="form-note reveal" style="margin-top:24px">{ANNUAL_NOTE}</p>
</div></section>
""" + cta_band('Your club is <span class="serif">waiting.</span>', "Grab a free 7-day pass and try the club closest to you.", f"{IMG}/gym-floor.jpg")


# ============================================================ LOCATION DETAIL TEMPLATE
AMENITIES = [
    ("Bootcamp Training Studio", "A dedicated studio for Valley Strong Bootcamp — our one-hour group HIIT."),
    ("Tons of Free Weights", "Racks, dumbbells and platforms for serious strength work."),
    ("Cardio Theatre", "Treadmills, bikes and climbers with entertainment to make the miles fly."),
    ("Hydro-Massage", "Unlimited massage-chair access is included with every membership."),
    ("30-Minute Circuit", "A guided full-body circuit when you want results on a schedule."),
    ("Certified Personal Trainers", "One-on-one coaching at select clubs."),
]


def loc_page(l):
    closed_banner = ""
    if l["closed"]:
        closed_banner = f"""
<section class="section section--tight"><div class="wrap">
  <div class="reveal" style="border:1px solid var(--accent);border-radius:14px;padding:22px 26px;background:var(--ink-2)">
    <h3 style="font-family:var(--font-display);text-transform:uppercase;margin-bottom:8px">Temporarily closed</h3>
    <p class="body-copy">This location is temporarily closed due to a fire. We're working on repairs and will reopen as soon as possible. Members are welcome at our <a href="fresno-ashlan.html" style="color:var(--accent-soft)">Ashlan &amp; Cedar</a> and <a href="fresno-herndon.html" style="color:var(--accent-soft)">Herndon &amp; First</a> clubs in the meantime.</p>
  </div>
</div></section>"""
    ig_html = f'<a href="https://www.instagram.com/{l["ig"]}" target="_blank" rel="noopener" style="color:var(--accent-soft)">@{l["ig"]}</a>' if l["ig"] else '<span style="color:var(--accent-soft)">Ask at the front desk</span>'
    city = l["label"].split("·")[0].strip()
    maps_q = l["addr"].replace("&amp;", "and").replace(" ", "+")
    return hero(
        f"Valley Fitness · {l['label']}", ["Your club in", f'<span class="serif">{city}.</span>'],
        f"Community, coaching, group classes and results — right here at {l['addr'].split(',')[0]}. Month-to-month memberships from $24.99, and your first 7 days are free.",
        img=f"{IMG}/{l['img']}", crumb=f'<a href="locations.html">Locations</a> &nbsp;/&nbsp; {l["label"]}',
        actions=[("Join This Club", JOIN, True), ("Get a Free Pass", "free-pass.html", False)],
        meta=[l["hours"].split("·")[0].strip(), f'Personal training: {l["pt"]}', "Month-to-month"], page=True,
    ) + closed_banner + f"""
<section class="section section--tight"><div class="wrap"><div class="loc-grid" data-stagger>
  <div class="loc-item"><h4>Visit</h4><a class="phone" href="https://maps.google.com/?q={maps_q}" target="_blank" rel="noopener">{l['addr'].replace(', ', '<br>', 1)}</a></div>
  <div class="loc-item"><h4>Call</h4><a class="phone" href="tel:{l['tel']}">{l['phone']}</a></div>
  <div class="loc-item"><h4>Hours</h4><span style="color:var(--accent-soft)">{l['hours']}</span></div>
  <div class="loc-item"><h4>Follow</h4>{ig_html}</div>
</div></div></section>
<section class="section section--light"><div class="wrap">
  <div class="cards-head"><div><p class="eyebrow"><span class="num">01</span> Memberships</p><h2 class="h-display reveal" style="font-size:clamp(34px,4.6vw,72px)">Two simple <span class="serif">plans</span></h2></div></div>
  <div class="price-grid" data-stagger style="grid-template-columns:repeat(2,1fr)">
    <div class="price-card"><h3>Basic</h3><div class="price-card__amt">$24.99<span>/mo</span></div>
      <p>Unlimited use of select Valley Fitness clubs, unlimited massage chairs, Bootcamp Fundamentals, a 2-week Bootcamp trial and the Trainerize app.</p>
      <a class="btn" href="{JOIN}" target="_blank" rel="noopener">Join Basic <span class="arr">→</span></a></div>
    <div class="price-card price-card--feat"><h3>Lifestyle</h3><div class="price-card__amt">All-in<span> · every club</span></div>
      <p>Unlimited use of ALL locations, unlimited Bootcamp + Group X, massage chairs, monthly challenges &amp; results tracking, full Trainerize app and online workouts.</p>
      <a class="btn btn--solid" href="{JOIN}" target="_blank" rel="noopener">Join Lifestyle <span class="arr">→</span></a></div>
  </div>
  <p class="form-note reveal" style="text-align:center;margin-top:22px">{ANNUAL_NOTE} Bootcamp membership $60/mo where offered.</p>
</div></section>
<section class="section"><div class="wrap">
  <div class="cards-head"><div><p class="eyebrow"><span class="num">02</span> Club amenities</p><h2 class="h-display reveal" style="font-size:clamp(34px,4.6vw,72px)">Inside this <span class="serif">club</span></h2></div></div>
  {rows(AMENITIES)}
  <p class="form-note reveal" style="margin-top:18px">Amenities vary by location — call {l['phone']} with questions.</p>
</div></section>
<section class="section section--light"><div class="wrap"><div class="intro-grid">
  <div><p class="eyebrow"><span class="num">03</span> Classes here</p><h2 class="h-display reveal">On the <span class="serif">schedule</span></h2></div>
  <div class="intro-grid__right">
    <p class="lede reveal">{l['classes']}</p>
    <div class="reveal"><a class="btn btn--dark" href="calendars.html">See the class calendar <span class="arr">→</span></a></div>
  </div>
</div></div></section>
<section class="section"><div class="wrap"><div class="intro-grid">
  <div><p class="eyebrow"><span class="num">04</span> Meet the manager</p><h2 class="h-display reveal">{l["mgr"]} has the <span class="serif">keys</span></h2></div>
  <div class="intro-grid__right">
    <p class="lede reveal">Every Valley Fitness club is run by a local manager focused on one thing: getting you moving at the right pace for your body and your goals.</p>
    <div class="reveal"><a class="inline-link" href="managers.html">Meet all the managers →</a></div>
  </div>
</div></div></section>
""" + cta_band(f'See you in <span class="serif">{city}.</span>',
               "Grab your free 7-day VIP pass, or join online in about two minutes.",
               f"{IMG}/{l['img']}", primary=("Get a Free Pass", "free-pass.html"), secondary=("Join Online", JOIN))


# ============================================================ MEMBERSHIPS
memberships_body = hero(
    "Memberships", ["Simple plans, no", '<span class="serif">contracts.</span>'],
    "Month-to-month, honest pricing, cancel any time in person or online. Pick your plan, pick your club, and start today — joining online takes about two minutes.",
    img=f"{IMG}/gym-floor.jpg", crumb="Memberships",
    actions=[("Join Online", JOIN, True), ("Try Us Free First", "free-pass.html", False)],
    meta=["Month-to-month", "No cash — debit/credit only", "Freeze any time for $5/mo"], page=True,
) + f"""
<section class="section"><div class="wrap">
  <div class="cards-head"><div><p class="eyebrow"><span class="num">01</span> Pick your plan</p><h2 class="h-display reveal" style="font-size:clamp(34px,4.6vw,72px)">Three ways to <span class="serif">train</span></h2></div></div>
  <div class="price-grid" data-stagger>
    <div class="price-card"><h3>Basic</h3><div class="price-card__amt">$24.99<span>/mo</span></div>
      <p>Unlimited use of select clubs · unlimited massage chairs · Bootcamp Fundamentals · 2-week Bootcamp trial pass · Trainerize app.</p>
      <a class="btn" href="{JOIN}" target="_blank" rel="noopener">Join Basic <span class="arr">→</span></a></div>
    <div class="price-card"><h3>Bootcamp</h3><div class="price-card__amt">$60<span>/mo</span></div>
      <p>Everything in Basic, plus unlimited Valley Strong Bootcamp — group HIIT that burns up to 900 calories an hour, with monthly challenges, prizes and team goals.</p>
      <a class="btn" href="{JOIN}" target="_blank" rel="noopener">Join Bootcamp <span class="arr">→</span></a></div>
    <div class="price-card price-card--feat"><h3>Lifestyle</h3><div class="price-card__amt">All-in<span> · every club</span></div>
      <p>Unlimited use of ALL locations, unlimited Bootcamp + Group X, massage chairs, monthly challenges &amp; results tracking, full Trainerize app and online workouts.</p>
      <a class="btn btn--solid" href="{JOIN}" target="_blank" rel="noopener">Join Lifestyle <span class="arr">→</span></a></div>
  </div>
  <p class="form-note reveal" style="text-align:center;margin-top:24px">{ANNUAL_NOTE} $3 key-card fee — waivable with the Valley Fitness mobile app. Month-to-month rates require checking-account EFT. Bootcamp/Lifestyle pricing excludes Fort Washington Fitness. Rates confirmed at your club.</p>
</div></section>
""" + split(
    "Good to know", "02", 'Honest terms, in plain <span class="serif">English</span>',
    ["Minimum age is 12 with a parent or guardian 18+. We're cash-free — debit or credit only. Need a break? Freeze your membership for $5 a month.",
     "Join online at join.valleyfitness.com or walk into any club. Cancel any time, in person or with our online form — no hoops, no hard feelings."],
    f"{IMG}/vip-pass.jpg", "Membership terms", rev=True, cta=("Read the full FAQ", "faq.html"), tag="No contracts"
) + cta_band('Not sure yet? Take <span class="serif">7 free days.</span>', "Full access — cardio, circuit, weights, classes, Hydromassage — free for a week.", f"{IMG}/bootcamp-3.jpg")


# ============================================================ LIFESTYLE MEMBERSHIP
lifestyle_body = hero(
    "New · Lifestyle Membership", ["One membership,", 'every <span class="serif">club.</span>'],
    "Elevate your fitness experience. The Lifestyle Membership is a comprehensive package that goes beyond the ordinary — every location, every class, every tool we have, in one plan.",
    img=f"{IMG}/class-energy.jpg", crumb="Lifestyle Membership",
    actions=[("Join Lifestyle", JOIN, True), ("Find a Location", "locations.html", False)],
    meta=["All 10 clubs", "Unlimited Bootcamp + Group X", "Trainerize included"], page=True,
) + f"""
<section class="section"><div class="wrap">
  <div class="cards-head"><div><p class="eyebrow"><span class="num">01</span> Everything, unlimited</p><h2 class="h-display reveal" style="font-size:clamp(34px,4.6vw,72px)">What's <span class="serif">inside</span></h2></div></div>
  {rows([
    ("Every Valley Fitness Club", "Unlimited use of ALL locations across the Central Valley and Central Coast — train wherever the day takes you."),
    ("Unlimited Bootcamp", "Every Valley Strong Bootcamp class, at every club — expert-led, calorie-burning group HIIT."),
    ("Group X Classes", "Zumba, yoga, Silver Sneakers and more, included."),
    ("Unlimited Massage Chairs", "Hydro-massage recovery whenever you want it."),
    ("Monthly Challenges", "Fresh goals, prizes and team energy every month."),
    ("Monthly Results Tracking", "Check-ins that keep your progress honest and your plan current."),
    ("Trainerize App — Full Access", "Workouts, schedules and coaching in your pocket, plus our online workout library."),
  ])}
  <p class="form-note reveal" style="margin-top:18px">{ANNUAL_NOTE}</p>
</div></section>
""" + cta_band('Go <span class="serif">all-in.</span>', "Join the Lifestyle Membership online in about two minutes — the journey starts here.", f"{IMG}/class-energy.jpg", primary=("Join Now", JOIN))


# ============================================================ BOOTCAMP
bootcamp_body = hero(
    "Group HIIT", ["Valley Strong", '<span class="serif">Bootcamp.</span>'],
    "Ready to take things to the next level? Burn fat and build lean muscle with instructor-led, one-hour HIIT — timed, high-energy intervals with short recoveries, for every skill level.",
    img=f"{IMG}/bootcamp-1.jpg", crumb="Bootcamp",
    actions=[("Get a Free Pass", "free-pass.html", True), ("See Class Times", "calendars.html", False)],
    meta=["Up to 900 cal/hour", "All skill levels", "$60/mo or in Lifestyle"], page=True,
) + split(
    "The format", "01", 'One hour. All <span class="serif">out.</span>',
    ["Every Bootcamp is a one-hour, instructor-led HIIT session: intervals of timed, high-energy exercises with short breaks in between. Mobility, conditioning, strength and core — the mix changes, the energy doesn't.",
     "Burn fat and build lean definition without bulk, at your own pace, with a coach in the room and a crew beside you."],
    f"{IMG}/bootcamp-3.jpg", "Bootcamp HIIT", cta=("See this week's classes", "calendars.html"), tag="Up to 900 cal/hr"
) + f"""
<section class="section section--light"><div class="wrap">
  <div class="cards-head"><div><p class="eyebrow"><span class="num">02</span> Included with Bootcamp</p><h2 class="h-display reveal" style="font-size:clamp(34px,4.6vw,72px)">More than a <span class="serif">class</span></h2></div></div>
  {rows([
    ("Unlimited Classes, Every Club", "Your Bootcamp membership works at every Valley Fitness location."),
    ("App Scheduling", "See schedules and book classes from the Valley Fitness app."),
    ("Class Variety", "Mobility, conditioning, strength and core — never the same week twice."),
    ("Monthly Challenges", "Prizes, team goals and community energy to keep you consistent."),
    ("Basic Benefits Included", "Everything in the Basic membership comes with it."),
  ])}
</div></section>
""" + cta_band('Try Bootcamp <span class="serif">free.</span>', "Basic members get a 2-week Bootcamp trial — and everyone's first 7 days are free.", f"{IMG}/bootcamp-2.jpg")


# ============================================================ GROUP X
groupx_body = hero(
    "Group X Classes", ["Fitness, with", '<span class="serif">friends.</span>'],
    "Group X classes offer a fun and exciting way to get in shape and improve your overall health and wellness — Zumba, yoga, Silver Sneakers and more, led by instructors who bring the energy.",
    img=f"{IMG}/groupx.jpg", crumb="Group X",
    actions=[("See Class Calendars", "calendars.html", True), ("Get a Free Pass", "free-pass.html", False)],
    meta=["Zumba · Yoga · Silver Sneakers", "All levels", "Included in Lifestyle"], page=True,
) + split(
    "Why group works", "01", 'Energy is <span class="serif">contagious</span>',
    ["Group support keeps you motivated when a solo workout wouldn't. Our Group X lineup builds strength, flexibility and endurance — and it's genuinely fun, which is why people keep coming back.",
     "Formats vary by club: Zumba, Zumba Gold, yoga, Dance Fitness, Body Sculpt, Circle 30 and Silver Sneakers. Check your club's calendar for this week's lineup."],
    f"{IMG}/hiit-2.jpg", "Group X class", cta=("Find your club's classes", "calendars.html"), tag="Fun first"
) + cta_band('Come try a <span class="serif">class.</span>', "Your free 7-day pass includes Group X — pick a class and jump in.", f"{IMG}/groupx.jpg")


# ============================================================ PERSONAL TRAINING
pt_body = hero(
    "Personal Training", ["Coaching,", 'one-on-<span class="serif">one.</span>'],
    "Our personal training program is designed to help you achieve your fitness goals in a supportive and motivating environment — certified trainers, individualized plans, real accountability.",
    img=f"{IMG}/personal-training.jpg", crumb="Personal Training",
    actions=[("Ask About Training", "contact.html#inquire", True), ("Find a Club", "locations.html", False)],
    meta=["Certified trainers", "Custom plans", "Select clubs"], page=True,
) + split(
    "How it works", "01", 'A plan built around <span class="serif">you</span>',
    ["Work one-on-one with certified experts with exercise-science backgrounds. Your trainer builds a customized workout plan around your goals — weight loss, muscle, endurance or overall wellness — and adjusts it as you progress.",
     "Expect expert nutrition and fitness advice, real accountability, and the kind of motivation that gets you to the gym on the days you'd skip."],
    f"{IMG}/personal-training.jpg", "Personal training session", cta=("Ask about availability", "contact.html#inquire"), tag="1-on-1"
) + f"""
<section class="section section--light"><div class="wrap"><div class="intro-grid">
  <div><p class="eyebrow"><span class="num">02</span> Where</p><h2 class="h-display reveal">Available at select <span class="serif">clubs</span></h2></div>
  <div class="intro-grid__right">
    <p class="lede reveal">Personal training is currently offered at Fresno Ashlan, Atascadero, Fresno Herndon and our Fort Washington Fitness affiliate — with more clubs coming soon.</p>
    <p class="body-copy reveal">Ask at your club's front desk or send us a note and we'll connect you with a trainer.</p>
  </div>
</div></div></section>
""" + cta_band('Train with a <span class="serif">pro.</span>', "Tell us your goal and your club — we'll take it from there.", f"{IMG}/personal-training.jpg", primary=("Ask About Training", "contact.html#inquire"))


# ============================================================ SILVER SNEAKERS
silver_body = hero(
    "Silver Sneakers", ["Fit over", '<span class="serif">fifty.</span>'],
    "SilverSneakers is a specially designed fitness program that celebrates the vitality and unique fitness needs of seniors — group classes, strength training, yoga and real community connection.",
    img=f"{IMG}/groupx.jpg", crumb="Silver Sneakers",
    actions=[("Check Eligibility", "faq.html", True), ("Find a Class", "calendars.html", False)],
    meta=["65+ insurance benefit", "All abilities", "Community first"], page=True,
) + split(
    "The program", "01", 'Vitality has no <span class="serif">age limit</span>',
    ["If you're 65+, SilverSneakers may already be included in your insurance plan — which means Valley Fitness could be covered for you. Classes are built for every ability level, with strength, balance, flexibility and heart.",
     "Just as important: the community. Silver Sneakers classes are where friendships happen — and where showing up gets easier every week."],
    f"{IMG}/groupx.jpg", "Silver Sneakers class", cta=("See class times", "calendars.html"), tag="Insurance benefit"
) + f"""
<section class="section section--light"><div class="wrap"><div class="intro-grid">
  <div><p class="eyebrow"><span class="num">02</span> Where to find it</p><h2 class="h-display reveal">Clubs with Silver <span class="serif">Sneakers</span></h2></div>
  <div class="intro-grid__right">
    <p class="lede reveal">Silver Sneakers classes currently run at Atascadero and Selma (including Silver Sneakers Circuit and Zumba Gold), with senior-friendly programming at every club.</p>
    <div class="reveal"><a class="btn btn--dark" href="contact.html#inquire">Ask about your club <span class="arr">→</span></a></div>
  </div>
</div></div></section>
""" + cta_band('An adventure toward a more vibrant <span class="serif">you.</span>', "Join us today and explore the benefits of the SilverSneakers program.", f"{IMG}/groupx.jpg", primary=("Check Eligibility", "faq.html"))


# ============================================================ FREE PASS
free_pass_body = hero(
    "Free 7-Day VIP Pass", ["Seven days,", 'on <span class="serif">us.</span>'],
    "Get your free pass and see what Valley Fitness is all about — full access to cardio, circuit training, free weights, Group X classes, Hydromassage and Bootcamp.",
    img=f"{IMG}/vip-pass.jpg", crumb="Free Pass",
    actions=[("Claim Your Pass", "#inquire", True), ("See Memberships", "memberships.html", False)],
    meta=["Full access", "7 days", "No obligation"], page=True,
) + form_section(
    "inquire", "01", "Claim your VIP pass",
    'Start your free <span class="serif">week</span>',
    "Tell us which club you want to try and what you're training for — we'll set up your pass and have it waiting at the front desk. Local residents 18+ with a valid photo ID.",
    "Request My Pass", light=True,
) + cta_band('Then keep it going from <span class="serif">$24.99.</span>', "If week one feels right, join online in about two minutes — month-to-month, no contracts.", f"{IMG}/gym-floor.jpg", primary=("See Memberships", "memberships.html"), secondary=("Join Online", JOIN))


# ============================================================ CALENDARS
def _cal_rows():
    out = ""
    for i, l in enumerate([x for x in LOCATIONS if not x["closed"]], 1):
        out += (f'<a class="row-item" href="{l["slug"]}.html"><span class="row-item__idx">{i:02d}</span>'
                f'<span class="row-item__title">{l["label"]}</span>'
                f'<span class="row-item__desc">{l["classes"]}</span><span class="row-item__arrow">→</span></a>')
    return f'<div class="rows reveal">{out}</div>'


calendars_body = hero(
    "Class Calendars", ["This week's", '<span class="serif">classes.</span>'],
    "Fitness class schedules at every club. Typical week: Valley Strong Bootcamp mornings (6–7a, 8–9a, 9:30–10:30a) and evenings (5:30–7:30p), yoga and dance mid-morning, Silver Sneakers at 10:15a.",
    img=f"{IMG}/bootcamp-2.jpg", crumb="Class Calendars",
    actions=[("Get a Free Pass", "free-pass.html", True), ("Find Your Club", "locations.html", False)],
    meta=["Live schedules in the app", "Bootcamp daily", "All levels welcome"], page=True,
) + f"""
<section class="section"><div class="wrap">
  <div class="cards-head"><div><p class="eyebrow"><span class="num">01</span> By club</p><h2 class="h-display reveal" style="font-size:clamp(34px,4.6vw,72px)">What runs <span class="serif">where</span></h2></div></div>
  {_cal_rows()}
  <p class="form-note reveal" style="margin-top:20px">Live, up-to-the-week calendars are in the Valley Fitness app and posted at every club. Schedules vary by location.</p>
</div></section>
""" + cta_band('Pick a class. <span class="serif">Show up.</span>', "Your free pass covers every class on the wall — Bootcamp included.", f"{IMG}/bootcamp-1.jpg")


# ============================================================ MANAGERS
def _mgr_cards():
    cards = ""
    shown = [l for l in LOCATIONS if l["mgr_img"]]
    for i, l in enumerate(shown, 1):
        cards += (f'<a class="card" href="{l["slug"]}.html"><div class="card__media"><img src="{IMG}/{l["mgr_img"]}" alt="{l["mgr"]} — Valley Fitness {l["label"]}" loading="lazy">'
                  f'<span class="card__num">{i:02d}</span><div class="card__label"><h3>{l["mgr"]}</h3><span class="go">{l["label"]} →</span></div></div></a>')
    return cards


managers_body = hero(
    "Meet the Managers", ["The people who", 'know the <span class="serif">way.</span>'],
    "All of our managers and trainers are focused on one thing: getting you moving. They understand that no two bodies are alike — and they'll work with you to get fit at the right pace.",
    img=f"{IMG}/groupx.jpg", crumb="Managers",
    actions=[("Find Your Club", "locations.html", True)], page=True,
) + f"""
<section class="section"><div class="wrap">
  <div class="cards-head"><div><p class="eyebrow"><span class="num">01</span> Club managers</p><h2 class="h-display reveal" style="font-size:clamp(34px,4.6vw,72px)">Your local <span class="serif">crew</span></h2></div></div>
  <div class="card-grid" data-stagger>{_mgr_cards()}</div>
  <p class="form-note reveal" style="margin-top:22px">Plus the crews in Gilroy, Hanford, Los Banos, Manteca, Modesto and Stockton — say hi at the front desk.</p>
</div></section>
""" + cta_band('Come say <span class="serif">hello.</span>', "Your club's manager will show you around — free pass in hand.", f"{IMG}/vip-pass.jpg")


# ============================================================ FAQ
faq_body = hero(
    "FAQ", ["Questions,", '<span class="serif">answered.</span>'],
    "The straight answers on pricing, passes, ages, guests, freezes and cancellations. Anything else — ask your club.",
    img=f"{IMG}/machines.jpg", crumb="FAQ",
    actions=[("Contact Us", "contact.html", True)], page=True,
) + f"""
<section class="section"><div class="wrap">
  <div class="cards-head"><div><p class="eyebrow"><span class="num">01</span> Membership</p><h2 class="h-display reveal" style="font-size:clamp(34px,4.6vw,72px)">Joining &amp; <span class="serif">pricing</span></h2></div></div>
  {accordion([
    ("What do memberships cost?", "Basic is $24.99/month and Bootcamp is $60.00/month (Bootcamp pricing excludes Fort Washington Fitness and legacy Manteca/Stockton/Modesto clubs). The new Lifestyle Membership includes every club and every class — ask your club for current rates. " + ANNUAL_NOTE),
    ("How do I join?", "Join online at join.valleyfitness.com in about two minutes, or walk into any club and we'll get you set up. Month-to-month rates require checking-account EFT."),
    ("Is there a free trial?", "Yes — a free 7-day Full Access VIP Pass covers cardio, circuit, free weights, Group X, Hydromassage and Bootcamp. Basic memberships also include a 2-week Bootcamp trial."),
    ("What's the minimum age?", "12 years old with a parent or guardian who is 18+."),
    ("Do you take cash?", "We're cash-free — debit and credit only. A $3 key-card fee applies, waivable with the Valley Fitness mobile app."),
  ])}
</div></section>
<section class="section section--light"><div class="wrap">
  <div class="cards-head"><div><p class="eyebrow"><span class="num">02</span> Day to day</p><h2 class="h-display reveal" style="font-size:clamp(34px,4.6vw,72px)">Guests, freezes &amp; <span class="serif">more</span></h2></div></div>
  {accordion([
    ("Can I bring a guest?", "Guests must be local residents 18+, with a photo ID showing date of birth and a local address, and a signed liability waiver. Some restrictions apply."),
    ("Can I freeze my membership?", "Yes — $5 per month keeps your membership on hold until you're back."),
    ("How do I cancel?", "In person at your club, or with the online form on our contact page. No hoops."),
    ("Do class times vary by club?", "Yes — hours, classes and amenities vary by location. Check your club's page or the app for the live calendar."),
    ("Is there personal training?", "At select clubs — currently Fresno Ashlan, Atascadero, Fresno Herndon and Fort Washington Fitness, with more coming soon."),
    ("Are there senior classes?", "Yes — Silver Sneakers and senior-friendly programming run at several clubs, and the program may be covered by your insurance if you're 65+."),
  ], open_first=False)}
</div></section>
""" + cta_band('Still curious? <span class="serif">Try it.</span>', "Seven free days answers most questions better than any FAQ.", f"{IMG}/gym-floor.jpg")


# ============================================================ CAREERS
careers_body = hero(
    "Careers", ["Work where", 'you <span class="serif">thrive.</span>'],
    "Interested in joining the Valley Fitness team? We hire people who love people — front desk, coaches, instructors and managers across ten clubs.",
    img=f"{IMG}/class-energy.jpg", crumb="Careers",
    actions=[("Apply Below", "#inquire", True)], page=True,
) + form_section(
    "inquire", "01", "Online application",
    'Join the <span class="serif">team</span>',
    "Tell us who you are and which club you'd love to work at — we'll reach out about current openings.",
    "Submit Application", light=True,
) + cta_band('Grow with the <span class="serif">Valley.</span>', "Ten clubs and counting — come build something with us.", f"{IMG}/groupx.jpg", primary=("Find a Club", "locations.html"))


# ============================================================ CONTACT
contact_body = hero(
    "Contact", ["Talk to your", '<span class="serif">club.</span>'],
    "Every Valley Fitness club is locally run — for the fastest answer, call your club directly or send a note below and the right team will get back to you.",
    img=f"{IMG}/vip-pass.jpg", crumb="Contact",
    actions=[("Find Your Club's Number", "locations.html", True)], page=True,
) + f"""
<section class="section section--tight"><div class="wrap"><div class="loc-grid" data-stagger>
  {''.join(f'<div class="loc-item"><h4>{l["label"]}</h4><a class="phone" href="tel:{l["tel"]}">{l["phone"]}</a></div>' for l in LOCATIONS[:6])}
</div>
<p class="form-note reveal" style="margin-top:14px">All clubs and numbers on the <a href="locations.html" style="color:var(--accent)">locations page</a> — including {FTW["label"]} at {FTW["phone"]}.</p>
</div></section>
""" + form_section(
    "inquire", "01", "Send a message",
    'How can we <span class="serif">help?</span>',
    "Questions about memberships, classes, training or your account — pick your club and we'll route it to the right team.",
    "Send It Over", light=True,
) + f"""
<section class="section" id="member-services"><div class="wrap"><div class="intro-grid">
  <div><p class="eyebrow"><span class="num">02</span> Member services</p><h2 class="h-display reveal">Freeze or <span class="serif">cancel</span></h2></div>
  <div class="intro-grid__right">
    <p class="lede reveal">Need a break? Freezes are $5/month. Cancelling? You can do it in person at your club or by sending us a message above with your name, club and membership number.</p>
    <p class="body-copy reveal">No hoops, no hard feelings — and the door's always open when you're ready to come back.</p>
  </div>
</div></div></section>
""" + cta_band('See you at the <span class="serif">club.</span>', "Ten clubs across the Valley — your first week is free.", f"{IMG}/hero-1.webp")


# ============================================================ LEGAL
def legal_page(title, intro):
    return hero(title, [title], intro, img=f"{IMG}/machines.jpg", crumb=title, page=True) + f"""
<section class="section section--tight"><div class="wrap" style="max-width:820px">
  <p class="body-copy reveal">This is a redesign demonstration of valleyfitness.com. The full {title.lower()} from Valley Fitness applies to all members and guests. For the complete, current policy, please contact your club — numbers on the <a href="locations.html" style="color:var(--accent)">locations page</a>.</p>
  <p class="body-copy reveal">Valley Fitness does not guarantee results, which can vary from individual to individual.</p>
</div></section>"""


privacy_body = legal_page("Privacy Policy", "How Valley Fitness collects, uses and protects your information.")
terms_body = legal_page("Terms of Use", "The terms that govern your use of our website and clubs.")


# ============================================================ BUILD ALL
S = "Valley Fitness"
PAGES = [
    ("index.html", f"{S} | Gyms in the Central Valley &amp; Central Coast | The Journey Starts Here", "Where fitness is life — 10 clubs, memberships from $24.99/mo with no contracts, Valley Strong Bootcamp, Group X classes and a free 7-day VIP pass.", "", home_body),
    ("locations.html", f"Locations | {S}", "Find a Valley Fitness club near you — Atwater, Atascadero, Fresno (×3), Gilroy, Madera, Selma, Visalia, plus Fort Washington Fitness in Fresno.", "locations.html", locations_body),
    ("memberships.html", f"Memberships | {S}", "Simple month-to-month plans: Basic $24.99/mo, Bootcamp $60/mo, and the all-club Lifestyle Membership. No contracts — freeze or cancel any time.", "memberships.html", memberships_body),
    ("lifestyle-membership.html", f"Lifestyle Membership | {S}", "One membership, every club — unlimited Bootcamp, Group X, massage chairs, monthly challenges, results tracking and the Trainerize app.", "memberships.html", lifestyle_body),
    ("bootcamp.html", f"Valley Strong Bootcamp — Group HIIT | {S}", "One-hour, instructor-led HIIT that burns up to 900 calories — all skill levels, every club, with monthly challenges and team energy.", "bootcamp.html", bootcamp_body),
    ("group-x.html", f"Group X Classes | {S}", "Zumba, yoga, Silver Sneakers and more — fun, high-energy group classes that build strength, flexibility and community.", "group-x.html", groupx_body),
    ("personal-training.html", f"Personal Training | {S}", "One-on-one coaching with certified trainers — customized plans, nutrition guidance and real accountability, at select clubs.", "", pt_body),
    ("silver-sneakers.html", f"Silver Sneakers | {S}", "Staying fit over 50 — the SilverSneakers program at Valley Fitness, possibly covered by your insurance at 65+.", "", silver_body),
    ("free-pass.html", f"Free 7-Day VIP Pass | {S}", "Get a free 7-day Full Access VIP Pass — cardio, circuit, free weights, Group X, Hydromassage and Bootcamp included.", "free-pass.html", free_pass_body),
    ("calendars.html", f"Class Calendars | {S}", "Fitness class schedules at every Valley Fitness club — Bootcamp, yoga, Zumba, Dance Fitness and Silver Sneakers.", "", calendars_body),
    ("managers.html", f"Meet the Managers | {S}", "Every Valley Fitness club is run by a local manager focused on getting you moving at the right pace.", "", managers_body),
    ("faq.html", f"FAQ | {S}", "Pricing, free passes, minimum age, guests, freezes and cancellations — the straight answers.", "", faq_body),
    ("careers.html", f"Careers | {S}", "Join the Valley Fitness team — front desk, coaches, instructors and managers across ten clubs.", "", careers_body),
    ("contact.html", f"Contact | {S}", "Talk to your club — every Valley Fitness location is locally run. Freeze, cancel or just ask a question.", "", contact_body),
    ("privacy.html", f"Privacy Policy | {S}", "How Valley Fitness collects, uses and protects your information.", "", privacy_body),
    ("terms.html", f"Terms of Use | {S}", "The terms that govern your use of our website and clubs.", "", terms_body),
    ("blog.html", f"Blog | {S}", "Training, HIIT, nutrition and healthy-habit guidance from the Valley Fitness team.", "blog.html", blog_index_body()),
]
for l in LOCATIONS:
    city = l["label"].split("·")[0].strip()
    PAGES.append((f"{l['slug']}.html",
                  f"Valley Fitness {l['label']} | Gym in {city}, CA",
                  f"Valley Fitness at {l['addr']} — month-to-month memberships from $24.99, Bootcamp, group classes and a free 7-day pass. Call {l['phone']}.",
                  "locations.html", loc_page(l)))

for fn, title, desc, active, body in PAGES:
    page(fn, title, desc, active, body)

for p in POSTS:
    page_sub(f"blog/{p['_slug']}.html", f"{p.get('title','Post')} | {S}", p.get("excerpt", "")[:160], blog_post_body(p))

print("\nDone:", len(PAGES) + len(POSTS), "pages (", len(POSTS), "blog posts )")
