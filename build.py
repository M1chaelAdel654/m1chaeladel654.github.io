"""Static site builder for Michael Adel's portfolio.

Usage:  python build.py
Reads   src/content.json + src/assets/*
Writes  dist/ (English at /, Arabic at /ar/) + sitemap.xml + robots.txt
No dependencies: plain Python 3.
"""
import json
import shutil
from datetime import date
from html import escape as e
from pathlib import Path

ROOT = Path(__file__).parent
SRC, DIST = ROOT / "src", ROOT / "dist"
C = json.loads((SRC / "content.json").read_text(encoding="utf-8"))
SITE = C["site"]
MEDIA = json.loads((SRC / "media.json").read_text(encoding="utf-8")) if (SRC / "media.json").exists() else {}
from icons import icon  # noqa: E402


def A(rel):
    """Asset URL with a cache-busting version from the file's mtime."""
    f = SRC / rel
    return f"/{rel}?v={int(f.stat().st_mtime) % 100000}" if f.exists() else f"/{rel}"

BASE = SITE["url"].rstrip("/")

ICONS = {
    "dl": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M12 4v11M7 10l5 5 5-5M5 20h14"/></svg>',
    "arrow": '<svg class="arr" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><path d="M5 12h14M13 6l6 6-6 6"/></svg>',
    "wa": '<svg viewBox="0 0 24 24" fill="currentColor"><path d="M12 2a10 10 0 0 0-8.6 15.1L2 22l5-1.3A10 10 0 1 0 12 2Zm0 18.2a8.2 8.2 0 0 1-4.2-1.2l-.3-.2-3 .8.8-2.9-.2-.3A8.2 8.2 0 1 1 12 20.2Zm4.5-6.1c-.2-.1-1.5-.7-1.7-.8-.2-.1-.4-.1-.6.1l-.8 1c-.1.2-.3.2-.5.1a6.7 6.7 0 0 1-3.3-2.9c-.2-.4.2-.4.7-1.3.1-.2 0-.3 0-.4l-.8-1.8c-.2-.5-.4-.4-.6-.4h-.5a1 1 0 0 0-.7.3 3 3 0 0 0-.9 2.2 5.2 5.2 0 0 0 1.1 2.7 11.8 11.8 0 0 0 4.5 4c1.7.7 2.3.8 3.2.6.5-.1 1.5-.6 1.7-1.2.2-.6.2-1.1.2-1.2l-.5-.3Z"/></svg>',
    "mail": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><rect x="3" y="5" width="18" height="14" rx="3"/><path d="m3 7 9 6 9-6"/></svg>',
    "play": '<svg viewBox="0 0 24 24" fill="currentColor"><path d="M4 3.5v17a1 1 0 0 0 1.5.9l15-8.5a1 1 0 0 0 0-1.8l-15-8.5A1 1 0 0 0 4 3.5Z"/></svg>',
    "web": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><circle cx="12" cy="12" r="9"/><path d="M3 12h18M12 3a14 14 0 0 1 0 18M12 3a14 14 0 0 0 0 18"/></svg>',
    "video": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><rect x="3" y="5" width="14" height="14" rx="3"/><path d="m17 10 4-2v8l-4-2"/></svg>',
    "linkedin": '<svg viewBox="0 0 24 24" fill="currentColor"><path d="M4.98 3.5a2.5 2.5 0 1 1 0 5 2.5 2.5 0 0 1 0-5ZM3 9h4v12H3zM9 9h3.8v1.7h.1c.5-1 1.8-2 3.8-2 4 0 4.8 2.6 4.8 6V21h-4v-5.6c0-1.3 0-3-1.9-3s-2.2 1.5-2.2 2.9V21H9z"/></svg>',
    "github": '<svg viewBox="0 0 24 24" fill="currentColor"><path d="M12 2a10 10 0 0 0-3.2 19.5c.5.1.7-.2.7-.5v-1.7c-2.8.6-3.4-1.3-3.4-1.3-.5-1.2-1.1-1.5-1.1-1.5-.9-.6.1-.6.1-.6 1 .1 1.5 1 1.5 1 .9 1.5 2.4 1.1 2.9.8.1-.6.4-1.1.6-1.3-2.2-.3-4.6-1.1-4.6-5a3.9 3.9 0 0 1 1-2.7 3.6 3.6 0 0 1 .1-2.7s.8-.3 2.7 1a9.4 9.4 0 0 1 5 0c1.9-1.3 2.7-1 2.7-1 .5 1.4.2 2.4.1 2.7a3.9 3.9 0 0 1 1 2.7c0 3.9-2.4 4.7-4.6 5 .4.3.7.9.7 1.9V21c0 .3.2.6.7.5A10 10 0 0 0 12 2Z"/></svg>',
    "youtube": '<svg viewBox="0 0 24 24" fill="currentColor"><path d="M23 7.2a3 3 0 0 0-2.1-2.1C19 4.6 12 4.6 12 4.6s-7 0-8.9.5A3 3 0 0 0 1 7.2 31 31 0 0 0 .5 12a31 31 0 0 0 .5 4.8 3 3 0 0 0 2.1 2.1c1.9.5 8.9.5 8.9.5s7 0 8.9-.5a3 3 0 0 0 2.1-2.1 31 31 0 0 0 .5-4.8 31 31 0 0 0-.5-4.8ZM9.7 15.1V8.9l5.8 3.1Z"/></svg>',
}

SECTIONS = [  # id, widget class shown in the tree
    ("home", "Hero"), ("work", "ProjectsGrid"), ("services", "ServicesList"),
    ("about", "AboutMe"), ("stack", "Pubspec"), ("contact", "ContactCTA"),
]


def page_url(lang):
    return f"{BASE}/" if lang == "en" else f"{BASE}/ar/"


def widget(id_, cls, inner, args=""):
    """Wrap a section in its Flutter-like open/close markers."""
    a = f'<span class="t-p">key: </span><span class="t-cls">ValueKey</span><span class="t-p">(</span><span class="t-str">\'{id_}\'</span><span class="t-p">),</span>' if not args else args
    return f'''
<section class="w" id="{id_}" data-widget="{cls}" aria-labelledby="{id_}-h">
  <code class="w__open" aria-hidden="true"><span class="t-cls">{cls}</span><span class="t-p">(</span> {a}<span class="caret"></span></code>
  <div class="w__body">{inner}</div>
  <code class="w__close" aria-hidden="true"><span class="t-p">),</span></code>
</section>'''


def schema(lang):
    t = C["seo"][lang]
    areas = C["areas"]["en"]
    same = [v for v in SITE["links"].values() if v]
    data = {
        "@context": "https://schema.org",
        "@graph": [
            {
                "@type": "Person", "@id": f"{BASE}/#person",
                "name": SITE["name"]["en"], "alternateName": SITE["name"]["ar"],
                "jobTitle": ["Flutter Developer", "Mobile App Developer", "Teaching Assistant"],
                "url": BASE + "/", "email": "mailto:" + SITE["email"], "telephone": SITE["phone"],
                "image": f"{BASE}/assets/michael-adel.jpg",
                "worksFor": {"@type": "CollegeOrUniversity", "name": "Nahda University — Faculty of Computer Science"},
                "alumniOf": {"@type": "CollegeOrUniversity", "name": "Nahda University"},
                "knowsAbout": ["Flutter", "Dart", "Mobile App Development", "Android", "iOS", "Clean Architecture", "BLoC", "Firebase", "REST APIs", "Paymob", "Next.js", "Web Development"],
                "knowsLanguage": ["ar", "en"],
                "address": {"@type": "PostalAddress", "addressRegion": "Minya", "addressCountry": "EG"},
                "sameAs": same,
            },
            {
                "@type": "ProfessionalService", "@id": f"{BASE}/#service",
                "name": f"{SITE['name']['en']} — Flutter & Mobile App Development",
                "url": BASE + "/", "telephone": SITE["phone"], "email": SITE["email"],
                "founder": {"@id": f"{BASE}/#person"}, "priceRange": "$$",
                "image": f"{BASE}/assets/og.png",
                "address": {"@type": "PostalAddress", "addressRegion": "Minya", "addressCountry": "EG"},
                "areaServed": [{"@type": "Place", "name": a} for a in areas],
                "serviceType": [s["en"]["title"] for s in C["services"]],
            },
            {
                "@type": "WebSite", "@id": f"{BASE}/#website", "url": BASE + "/",
                "name": SITE["name"]["en"], "inLanguage": ["en", "ar"], "publisher": {"@id": f"{BASE}/#person"},
            },
            {
                "@type": "ItemList", "name": "Projects",
                "itemListElement": [
                    {"@type": "ListItem", "position": i + 1, "item": {
                        "@type": "SoftwareApplication" if "Android" in p["platforms"] else "WebSite",
                        "name": p[lang]["name"], "description": p[lang]["desc"],
                        **({"operatingSystem": "Android", "applicationCategory": "EducationalApplication" if p["cat"] == "education" else "BusinessApplication"} if "Android" in p["platforms"] else {}),
                        **({"url": p["links"].get("play") or p["links"].get("web")} if p["links"] else {}),
                        "author": {"@id": f"{BASE}/#person"},
                    }} for i, p in enumerate(C["projects"])
                ],
            },
        ],
    }
    return json.dumps(data, ensure_ascii=False, indent=1)


def head(lang):
    t = C["seo"][lang]
    url = page_url(lang)
    return f'''<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{e(t["title"])}</title>
<meta name="description" content="{e(t["description"])}">
<meta name="keywords" content="{e(t["keywords"])}">
<meta name="author" content="{e(SITE["name"]["en"])}">
<meta name="robots" content="index, follow, max-image-preview:large">
<meta name="theme-color" content="#090c11">
<link rel="canonical" href="{url}">
<link rel="alternate" hreflang="en" href="{page_url("en")}">
<link rel="alternate" hreflang="ar" href="{page_url("ar")}">
<link rel="alternate" hreflang="x-default" href="{page_url("en")}">
<meta property="og:type" content="profile">
<meta property="og:site_name" content="{e(SITE["name"][lang])}">
<meta property="og:title" content="{e(t["title"])}">
<meta property="og:description" content="{e(t["description"])}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{BASE}/assets/og.png">
<meta property="og:locale" content="{"ar_EG" if lang == "ar" else "en_US"}">
<meta property="og:locale:alternate" content="{"en_US" if lang == "ar" else "ar_EG"}">
<meta name="twitter:card" content="summary_large_image">
<meta name="geo.region" content="EG-MN">
<meta name="geo.placename" content="Minya, Egypt">
<link rel="icon" href="/assets/favicon.svg" type="image/svg+xml">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=IBM+Plex+Sans+Arabic:wght@400;500;600;700&family=Inter:wght@400;500;600&family=JetBrains+Mono:wght@400;500&family=Space+Grotesk:wght@500;600;700&display=swap">
<link rel="stylesheet" href="{A("assets/style.css")}">
<script type="application/ld+json">{schema(lang)}</script>'''


def build(lang):
    U = C["ui"][lang]
    other = "ar" if lang == "en" else "en"
    name, other_name = SITE["name"][lang], SITE["name"][other]
    wa = f"https://wa.me/{SITE['whatsapp']}"

    # ---------- top bar ----------
    nav = "".join(f'<a href="#{k}">{e(v)}</a>' for k, v in U["nav"].items())
    lang_pill = (f'<span class="on">EN</span><span>ع</span>' if lang == "en" else f'<span class="on">ع</span><span>EN</span>')
    topbar = f'''
<header class="topbar">
  <div class="topbar__in">
    <a class="logo" href="{"/" if lang == "en" else "/ar/"}" aria-label="{e(name)}"><span class="t-cls">Michael</span><b>Adel</b><span class="t-p">()</span></a>
    <nav class="nav" aria-label="Main">{nav}</nav>
    <div class="tools">
      <button class="btn-chip" id="debugBtn" type="button" aria-pressed="false" title="Show layout outlines">{U["debug"]}</button>
      <a class="lang" href="{"/ar/" if lang == "en" else "/"}" hreflang="{other}" lang="{other}" data-lang-switch aria-label="{e(U["switch"])}">{lang_pill}</a>
      <button class="menu-btn" type="button" aria-label="Menu" aria-expanded="false">☰</button>
    </div>
  </div>
</header>'''

    # ---------- inspector rail ----------
    items = []
    for i, (sid, cls) in enumerate(SECTIONS):
        g = "└─ " if i == len(SECTIONS) - 1 else "├─ "
        items.append(f'<li><a href="#{sid}"><span class="g">    {g}</span>{cls}<span class="dot"></span></a></li>')
    inspector = f'''
<aside class="inspector" aria-hidden="true">
  <div class="inspector__title">Widget Inspector</div>
  <ul class="tree">
    <li><span class="n"><span class="g"></span>MaterialApp</span></li>
    <li><span class="n"><span class="g">└─ </span>Scaffold</span></li>
    <li><span class="n"><span class="g">  └─ </span>Column</span></li>
    {"".join(items)}
  </ul>
  <div class="inspector__props">
    <div><b>selected:</b> <span class="t-cls" id="propW">Hero</span></div>
    <div><b>locale:</b> <span class="v">'{lang}'</span></div>
    <div><b>textDirection:</b> <span class="v">{"rtl" if lang == "ar" else "ltr"}</span></div>
    <div><b>platform:</b> <span class="v">android · ios · web</span></div>
  </div>
</aside>'''

    # ---------- hero ----------
    stats = f'''
<div class="stats rv" data-w="Row">
  <div class="stat"><span class="k">apps</span><span class="v" data-to="18" data-suffix="+">18+</span><span class="l">{U["stat_apps"]}</span></div>
  <div class="stat"><span class="k">videos</span><span class="v" data-to="42" data-suffix="+">42+</span><span class="l">{U["stat_videos"]}</span></div>
  <div class="stat"><span class="k">views</span><span class="v" data-to="22" data-suffix="K+">22K+</span><span class="l">{U["stat_views"]}</span></div>
  <div class="stat"><span class="k">gpa</span><span class="v" data-to="3.73">3.73</span><span class="l">{U["stat_gpa"]}</span></div>
</div>'''
    phone = '''
<div class="device-wrap" data-w="Device" aria-hidden="true">
  <div class="device">
    <div class="device__notch"></div>
    <div class="screen">
      <div class="s-bar"><b>%s</b><span class="av"></span></div>
      <div class="s-card"><small>%s</small><strong>%s</strong><div class="prog"><i></i></div></div>
      <div class="s-tile"><span class="ic" style="background:#ffd6a5"></span><span class="tx"><i></i><i></i></span></div>
      <div class="s-tile"><span class="ic" style="background:#caffbf"></span><span class="tx"><i></i><i></i></span></div>
      <div class="s-tile"><span class="ic" style="background:#bde0fe"></span><span class="tx"><i></i><i></i></span></div>
      <div class="s-fab">+</div>
    </div>
  </div>
  <div class="tags">
    <span class="l t1">AppBar</span>
    <span class="r t2">Card</span>
    <span class="l t3">ListTile</span>
    <span class="r t4">ListView</span>
    <span class="r t5">FAB</span>
  </div>
</div>''' % (("منصتي" if lang == "ar" else "My Platform"), ("تقدّم الكورس" if lang == "ar" else "Course progress"), ("68٪" if lang == "ar" else "68%"))

    clients = "".join(f"<span>{e(c)}</span>" for c in C["clients"][lang]) * 2
    hero_inner = f'''
<div class="hero__grid">
  <div>
    <p class="hero__eyebrow rv"><span class="pulse"></span>{e(U["hero_eyebrow"])}</p>
    <h1 id="home-h" class="rv">
      <span class="name" data-split>{e(U["hero_h1_name"])}<span class="ghost" aria-hidden="true" lang="{other}">{e(other_name)}</span></span>
      <span class="role"><em>{e(U["hero_h1_role"])}</em></span>
    </h1>
    <p class="hero__lead rv">{e(U["hero_lead"])}</p>
    <div class="btns rv" data-w="Row">
      <a class="btn btn--primary" href="{wa}" target="_blank" rel="noopener">{ICONS["wa"]}{e(U["cta_primary"])}</a>
      <a class="btn" href="#work">{e(U["cta_secondary"])}{ICONS["arrow"]}</a>
    </div>
  </div>
  {phone}
</div>
{stats}
<div class="ticker" data-w="ListView">
  <div class="ticker__label">// {e(U["built_for"])}</div>
  <div class="ticker__track"><div class="ticker__row">{clients}</div></div>
</div>'''
    hero = widget("home", "Hero", hero_inner,
                  args='<span class="t-p">locale: </span><span class="t-str">\'%s\'</span><span class="t-p">,</span>' % lang).replace('class="w"', 'class="w hero"', 1)

    # ---------- projects ----------
    cats = ["education", "health", "business", "network", "finance"]
    count = {c: sum(p["cat"] == c for p in C["projects"]) for c in cats}
    chips = f'<button class="chip" type="button" data-cat="all" aria-pressed="true">{U["filter_all"]}<span class="c">{len(C["projects"])}</span></button>'
    chips += "".join(f'<button class="chip" type="button" data-cat="{c}" aria-pressed="false">{U["cat"][c]}<span class="c">{count[c]}</span></button>' for c in cats if count[c])
    cards = []
    n = len(C["projects"])
    rest = n - 2
    spans = [3, 3] + [2] * (rest - rest % 3) + ({0: [], 1: [6], 2: [3, 3]}[rest % 3])
    for i, p in enumerate(C["projects"]):
        P = p[lang]
        M = MEDIA.get(p["slug"], {})
        alt = f'{P["name"]} — {"تصميم وتطوير مايكل عادل" if lang == "ar" else "built by Michael Adel, Flutter developer"}'
        # ---- logo / icon tile
        logo = M.get("icon") or M.get("site_icon")
        tile = (f'<img src="{A(logo)}" alt="{e(P["name"])} logo" width="52" height="52" loading="lazy" decoding="async">'
                if logo else icon(p["icon"]))
        # ---- media area
        if M.get("shot"):
            dom = p["links"]["web"].split("//")[1].strip("/")
            phone = ""
            if M.get("phone"):
                phone = f'<div class="mini-phone"><img src="{A(M["phone"][0])}" alt="{e(alt)} — app" width="270" height="585" loading="lazy" decoding="async"></div>'
            media = f'''
  <div class="media media--web">
    <div class="browser">
      <div class="browser__bar"><i></i><i></i><i></i><span>{dom}</span></div>
      <div class="browser__view"><img src="{A(M.get("full", M["shot"]))}" alt="{e(alt)} — website" width="900" height="560" loading="lazy" decoding="async"></div>
    </div>{phone}
  </div>'''
        elif M.get("phone"):
            imgs = "".join(f'<div class="ph ph{k}"><img src="{A(s)}" alt="{e(alt)} — screen {k + 1}" width="270" height="585" loading="lazy" decoding="async"></div>' for k, s in enumerate(M["phone"][:3]))
            media = f'<div class="media media--app">{imgs}</div>'
        else:
            media = f'''
  <div class="media media--art" aria-hidden="true">
    <div class="art__rings"><i></i><i></i><i></i></div>
    <div class="art__ic">{icon(p["icon"])}</div>
    <code class="art__code">{"".join(w.capitalize() for w in p["slug"].split("-"))}App()</code>
  </div>'''
        links = []
        if p["links"].get("play"): links.append(f'<a href="{p["links"]["play"]}" target="_blank" rel="noopener">{ICONS["play"]}{U["link_play"]}</a>')
        if p["links"].get("web"): links.append(f'<a href="{p["links"]["web"]}" target="_blank" rel="noopener">{ICONS["web"]}{U["link_web"]}</a>')
        if p["links"].get("video"): links.append(f'<a href="{p["links"]["video"]}" target="_blank" rel="noopener">{ICONS["video"]}{U["link_video"]}</a>')
        plats = "".join(f'<span class="pill p">{x}</span>' for x in p["platforms"])
        stk = "".join(f'<span class="pill">{e(x)}</span>' for x in p["stack"])
        cls = "".join(w.capitalize() for w in p["slug"].split("-")) + "App"
        big = " big" if spans[i] >= 3 else ""
        cards.append(f'''
<article class="card rv{big}" data-cat="{p["cat"]}" style="--c:{p["color"]};--span:{spans[i]};--i:{i % 3}">
  {media}{f'<span class="dl">{ICONS["dl"]}<b>{p["downloads"]}</b> {U["downloads"]}</span>' if p.get("downloads") else ""}
  <div class="card__body">
    <div class="card__top">
      <div class="app-ic{" has-logo" if logo else ""}">{tile}</div>
      <div><span class="card__cls">{cls}()</span><h3>{e(P["name"])}</h3></div>
    </div>
    <p>{e(P["desc"])}</p>
    <div class="meta">{plats}{stk}</div>
    <div class="card__links">{"".join(links)}</div>
  </div>
</article>''')
    work = widget("work", "ProjectsGrid", f'''
<p class="kicker">// {e(U["nav"]["work"])} · {len(C["projects"])}</p>
<h2 class="h2" id="work-h">{e(U["work_title"])}</h2>
<p class="lead">{e(U["work_lead"])}</p>
<div class="chips" role="group">{chips}</div>
<div class="grid">{"".join(cards)}</div>''')

    # ---------- services ----------
    rows = "".join(f'''
<div class="svc__row rv">
  <span class="svc__n">{i + 1:02d}</span>
  <h3 class="svc__t">{e(s[lang]["title"])}<small>{s["widget"]}()</small></h3>
  <p class="svc__b">{e(s[lang]["body"])}</p>
  <span class="svc__a" aria-hidden="true">→</span>
</div>''' for i, s in enumerate(C["services"]))
    services = widget("services", "ServicesList", f'''
<p class="kicker">// {e(U["nav"]["services"])}</p>
<h2 class="h2" id="services-h">{e(U["services_title"])}</h2>
<p class="lead">{e(U["services_lead"])}</p>
<div class="svc">{rows}</div>''')

    # ---------- about ----------
    steps = "".join(f'<li><span class="when">{t["when"]}</span><h3>{e(t[lang]["title"])}</h3><p>{e(t[lang]["org"])}</p></li>' for t in C["timeline"])
    about = widget("about", "AboutMe", f'''
<div class="about">
  <div class="about__text rv">
    <div class="portrait"><div>MA</div></div>
    <p class="kicker">// {e(U["nav"]["about"])}</p>
    <h2 class="h2" id="about-h">{e(U["about_title"])}</h2>
    <p>{e(U["about_body"])}</p>
  </div>
  <ol class="stepper rv" data-w="Stepper">{steps}</ol>
</div>''')

    # ---------- stack ----------
    lines = ['<span class="ln"><span class="t-kw">name</span><span class="t-p">:</span> <span class="t-str">michael_adel</span></span>',
             '<span class="ln"><span class="t-kw">description</span><span class="t-p">:</span> <span class="t-str">Flutter &amp; mobile app developer</span></span>',
             '<span class="ln"><span class="t-kw">environment</span><span class="t-p">:</span></span>',
             '<span class="ln">  <span class="t-kw">sdk</span><span class="t-p">:</span> <span class="t-num">"&gt;=2020.0.0"</span>  <span class="t-cm"># coding since</span></span>',
             '<span class="ln"></span>',
             '<span class="ln"><span class="t-kw">dependencies</span><span class="t-p">:</span></span>']
    lines += [f'<span class="ln">  <span class="t-cls">{k}</span><span class="t-p">:</span> <span class="t-str">{v}</span></span>' for k, v in C["stack"]]
    lines += ['<span class="ln"></span>', '<span class="ln"><span class="t-kw">dev_dependencies</span><span class="t-p">:</span></span>',
              '<span class="ln">  <span class="t-cls">teaching</span><span class="t-p">:</span> <span class="t-str">^nahda_university</span></span>',
              '<span class="ln">  <span class="t-cls">youtube</span><span class="t-p">:</span> <span class="t-str">^42_videos</span></span>']
    stack = widget("stack", "Pubspec", f'''
<p class="kicker">// {e(U["nav"]["stack"])}</p>
<h2 class="h2" id="stack-h">{e(U["stack_lead"])}</h2>
<div class="code rv" data-w="CodeView">
  <div class="code__bar"><i></i><i></i><i></i><span>{U["stack_title"]}</span></div>
  <pre><code>{"".join(l.replace('<span class="ln">', f'<span class="ln" style="--l:{k}">', 1) for k, l in enumerate(lines))}</code></pre>
</div>''')

    # ---------- contact ----------
    areas = "".join(f"<li>{e(a)}</li>" for a in C["areas"][lang])
    contact = widget("contact", "ContactCTA", f'''
<div class="contact rv" data-w="Container">
  <p class="kicker">// {e(U["nav"]["contact"])}</p>
  <h2 class="h2" id="contact-h">{e(U["contact_title"])}</h2>
  <p class="lead">{e(U["contact_lead"])}</p>
  <div class="btns">
    <a class="btn btn--primary" href="{wa}" target="_blank" rel="noopener">{ICONS["wa"]}{e(U["contact_whatsapp"])}</a>
    <a class="btn" href="mailto:{SITE["email"]}">{ICONS["mail"]}{e(U["contact_email"])}</a>
  </div>
  <div class="areas">
    <h3>// {e(U["areas_title"])}</h3>
    <ul>{areas}</ul>
  </div>
</div>''')

    social = "".join(f'<a href="{SITE["links"][k]}" target="_blank" rel="noopener me" aria-label="{k}">{ICONS[k]}</a>' for k in ("linkedin", "github", "youtube") if SITE["links"].get(k))
    footer = f'''
<footer class="footer">
  <span>© {date.today().year} · {e(U["footer"])}</span>
  <div class="social">{social}<a href="{wa}" target="_blank" rel="noopener" aria-label="WhatsApp">{ICONS["wa"]}</a><a href="mailto:{SITE["email"]}" aria-label="Email">{ICONS["mail"]}</a></div>
</footer>'''

    wipe = f'<div class="wipe" aria-hidden="true"><i>{e(SITE["name"]["en"])}</i><i>{e(SITE["name"]["ar"])}</i></div>'

    return f'''<!DOCTYPE html>
<html lang="{lang}" dir="{"rtl" if lang == "ar" else "ltr"}">
<head>
{head(lang)}
</head>
<body>
{wipe}
{topbar}
<div class="shell">
{inspector}
<main>
<div class="progress" aria-hidden="true"><i></i></div>
{hero}
{work}
{services}
{about}
{stack}
{contact}
{footer}
</main>
</div>
<div class="toast" aria-hidden="true"><b>⚡</b><span>Hot reload · <span class="t-cls" id="toastW">Hero</span> rebuilt in <span id="toastMs">12</span>ms</span></div>
<script src="{A("assets/app.js")}" defer></script>
</body>
</html>'''


def main():
    if DIST.exists():
        shutil.rmtree(DIST)
    shutil.copytree(SRC / "assets", DIST / "assets")
    # root-level files that must stay at the site root (e.g. AdMob's app-ads.txt)
    for f in ("app-ads.txt",):
        if (ROOT / f).exists():
            shutil.copy(ROOT / f, DIST / f)
    (DIST / "index.html").write_text(build("en"), encoding="utf-8")
    (DIST / "ar").mkdir()
    (DIST / "ar" / "index.html").write_text(build("ar"), encoding="utf-8")

    today = date.today().isoformat()
    alt = f'<xhtml:link rel="alternate" hreflang="en" href="{page_url("en")}"/><xhtml:link rel="alternate" hreflang="ar" href="{page_url("ar")}"/>'
    urls = "".join(f'<url><loc>{page_url(l)}</loc><lastmod>{today}</lastmod>{alt}</url>' for l in ("en", "ar"))
    (DIST / "sitemap.xml").write_text(
        f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">{urls}</urlset>\n',
        encoding="utf-8")
    (DIST / "robots.txt").write_text(f"User-agent: *\nAllow: /\n\nSitemap: {BASE}/sitemap.xml\n", encoding="utf-8")
    print("Built ->", DIST)


if __name__ == "__main__":
    main()
