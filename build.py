"""Static site builder for Michael Adel's client-facing portfolio.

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
from urllib.parse import quote

ROOT = Path(__file__).parent
SRC, DIST = ROOT / "src", ROOT / "dist"
C = json.loads((SRC / "content.json").read_text(encoding="utf-8"))
SITE = C["site"]
ARTICLES = json.loads((SRC / "articles.json").read_text(encoding="utf-8")) if (SRC / "articles.json").exists() else []
MEDIA = json.loads((SRC / "media.json").read_text(encoding="utf-8")) if (SRC / "media.json").exists() else {}
LAND = json.loads((SRC / "landing.json").read_text(encoding="utf-8")) if (SRC / "landing.json").exists() else {"services": {}, "cities": {}}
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

GROUP = {"education": "teachers", "health": "clinics"}  # everything else -> business


def page_url(lang):
    return f"{BASE}/" if lang == "en" else f"{BASE}/ar/"


def schema(lang):
    t = C["seo"][lang]
    areas = C["areas"]["en"]
    same = [v for v in SITE["links"].values() if v]
    data = {
        "@context": "https://schema.org",
        "@graph": [
            {
                "@type": "Person", "@id": f"{BASE}/#person",
                "name": SITE["name"]["en"], "alternateName": [SITE["name"]["ar"], "Michael Adel Flutter Developer", "مايكل عادل مبرمج تطبيقات"],
                "description": t["description"],
                "jobTitle": ["Mobile App Developer", "Website Developer", "Flutter Developer", "Teaching Assistant"],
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
                "image": f"{BASE}/assets/og.jpg",
                "address": {"@type": "PostalAddress", "addressRegion": "Minya", "addressCountry": "EG"},
                "areaServed": [{"@type": "Place", "name": a} for a in areas],
                "serviceType": [s["en"]["title"] for s in C["services"]],
                "description": C["seo"]["en"]["description"], "knowsLanguage": ["ar", "en"],
                "contactPoint": {"@type": "ContactPoint", "contactType": "sales", "telephone": SITE["phone"], "availableLanguage": ["Arabic", "English"]},
            },
            {
                "@type": "FAQPage", "@id": f"{page_url(lang)}#faq", "inLanguage": lang,
                "mainEntity": [{"@type": "Question", "name": q[lang][0],
                                "acceptedAnswer": {"@type": "Answer", "text": q[lang][1]}} for q in C["faq"]],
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


def head(lang, path="", title=None, desc=None, ld=None, og_type="profile", single=False):
    t = dict(C["seo"][lang])
    if title: t["title"] = title
    if desc: t["description"] = desc
    url = page_url(lang) + path
    ld = ld if ld is not None else schema(lang)
    return f'''<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{e(t["title"])}</title>
<meta name="description" content="{e(t["description"])}">
<meta name="keywords" content="{e(t["keywords"])}">
<meta name="author" content="{e(SITE["name"]["en"])}">
<meta name="robots" content="index, follow, max-image-preview:large">
<meta name="theme-color" content="#fbf8f3">
<link rel="canonical" href="{url}">
{"" if single else f'''<link rel="alternate" hreflang="en" href="{page_url("en")}{path}">
<link rel="alternate" hreflang="ar" href="{page_url("ar")}{path}">
<link rel="alternate" hreflang="x-default" href="{page_url("en")}{path}">'''}
<meta property="og:type" content="{og_type}">
<meta property="og:site_name" content="{e(SITE["name"][lang])}">
<meta property="og:title" content="{e(t["title"])}">
<meta property="og:description" content="{e(t["description"])}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{BASE}/assets/og.jpg">
<meta property="og:locale" content="{"ar_EG" if lang == "ar" else "en_US"}">
<meta property="og:locale:alternate" content="{"en_US" if lang == "ar" else "ar_EG"}">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="{e(SITE["name"][lang])}">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{e(t["title"])}">
<meta name="twitter:description" content="{e(t["description"])}">
<meta name="twitter:image" content="{BASE}/assets/og.jpg">
<meta name="geo.region" content="EG-MN">
<meta name="geo.placename" content="Minya, Egypt">
<link rel="icon" href="/assets/favicon.svg" type="image/svg+xml">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=IBM+Plex+Sans+Arabic:wght@400;500;600;700&family=Inter:wght@400;500;600;700&display=swap">
<link rel="stylesheet" href="{A("assets/style.css")}">
<script>document.documentElement.classList.add("js")</script>
<script type="application/ld+json">{ld}</script>'''


def home_of(lang):
    return "/" if lang == "en" else "/ar/"


def wa_link(lang):
    return f"https://wa.me/{SITE['whatsapp']}?text={quote(C['ui'][lang]['wa_text'])}"


def header_html(lang, path="", single=False):
    U = C["ui"][lang]
    other = "ar" if lang == "en" else "en"
    name, wa, home = SITE["name"][lang], wa_link(lang), home_of(lang)
    pre = "" if not path else home
    nav = "".join(f'<a href="{home if k == "blog" else pre}{"blog/" if k == "blog" else "#" + k}">{e(v)}</a>' for k, v in U["nav"].items())
    return f'''
<header class="top">
  <div class="wrap top__in">
    <a class="brand" href="{home}"><span class="brand__mark">M</span><span><b>{e(name)}</b><small>{e(U["footer"].split("·")[-1].strip())}</small></span></a>
    <nav class="nav" id="nav" aria-label="Main">{nav}
      <a class="nav__cta btn btn--wa btn--sm" href="{wa}" target="_blank" rel="noopener">{ICONS["wa"]}{e(U["nav_cta"])}</a>
    </nav>
    <div class="top__tools">
      <a class="lang" href="{home_of(other)}{"" if single else path}" hreflang="{other}" lang="{other}">{e(U["switch"])}</a>
      <button class="menu-btn" type="button" aria-label="Menu" aria-controls="nav" aria-expanded="false"><i></i><i></i><i></i></button>
    </div>
  </div>
</header>'''


def footer_html(lang):
    U, wa = C["ui"][lang], wa_link(lang)
    social = "".join(f'<a href="{SITE["links"][k]}" target="_blank" rel="noopener me" aria-label="{k}">{ICONS[k]}</a>' for k in ("linkedin", "github", "youtube") if SITE["links"].get(k))
    about = f'<a class="foot__link" href="{home_of(lang)}about/">{e(U["about_link"])}</a>'
    home = home_of(lang)
    nav = ""
    if LAND["services"]:
        L = LAND["ui"][lang]
        nav = f'''
  <div class="wrap foot__nav">
    <div><h2>{e(L["services"])}</h2><ul>{"".join(f'<li><a href="{home}services/{k}/">{e(v[lang]["title"])}</a></li>' for k, v in LAND["services"].items())}</ul></div>
    <div><h2>{e(L["cities"])}</h2><ul>{"".join(f'<li><a href="{home}hire/{k}/">{e(v[lang]["h1"])}</a></li>' for k, v in LAND["cities"].items())}</ul></div>
  </div>'''
    return f'''
<footer class="foot">{nav}
  <div class="wrap foot__in">
    <span>© {date.today().year} · {e(U["footer"])} · {about}</span>
    <div class="social"><a href="{wa}" target="_blank" rel="noopener" aria-label="WhatsApp">{ICONS["wa"]}</a><a href="mailto:{SITE["email"]}" aria-label="Email">{ICONS["mail"]}</a>{social}</div>
  </div>
</footer>
<a class="fab" href="{wa}" target="_blank" rel="noopener" aria-label="{e(U["float_wa"])}">{ICONS["wa"]}<span>{e(U["float_wa"])}</span></a>'''


def page(lang, main_html, path="", single=False, **kw):
    return f'''<!DOCTYPE html>
<html lang="{lang}" dir="{"rtl" if lang == "ar" else "ltr"}">
<head>
{head(lang, path, single=single, **kw)}
</head>
<body>
{header_html(lang, path, single)}
<main>
{main_html}
</main>
{footer_html(lang)}
<script src="{A("assets/app.js")}" defer></script>
</body>
</html>'''


def build(lang):
    U = C["ui"][lang]
    name = SITE["name"][lang]
    wa = wa_link(lang)
    home = home_of(lang)

    # ---------- hero ----------
    hp = MEDIA.get("el-hawy", {})
    visual = ""
    if hp.get("shot") and hp.get("phone"):
        visual = f'''
  <div class="hero__visual" aria-hidden="true">
    <div class="browser"><div class="browser__bar"><i></i><i></i><i></i></div><img src="{A(hp["shot"])}" alt="" width="900" height="560" fetchpriority="high"></div>
    <div class="phone"><img src="{A(hp["phone"][0])}" alt="" width="540" height="960"></div>
    <div class="float float--a">{icon("check")}<span>{e(U["hero_badge"])}</span></div>
    <div class="float float--b"><b>{e(U["stats"][1][0])}</b><span>{e(U["stats"][1][1])}</span></div>
  </div>'''
    def counted(v):
        import re
        m = re.search(r"\d+", v)
        return f'<b data-count="{m.group()}" data-tpl="{e(v.replace(m.group(), "#", 1))}">{e(v)}</b>' if m else f"<b>{e(v)}</b>"
    stats = "".join(f'<li>{counted(v)}<span>{e(l)}</span></li>' for v, l in U["stats"])
    clients = "".join(f"<li>{e(c)}</li>" for c in C["clients"][lang])
    words = U["rotate"]
    rot = f'<span class="rot" data-words="{e(json.dumps(words, ensure_ascii=False))}"><b>{e(words[0])}</b></span>'
    underline = '<svg class="hl__u" viewBox="0 0 200 20" preserveAspectRatio="none" aria-hidden="true"><path d="M3 14C40 6 90 4 197 9" /></svg>'
    hero = f'''
<section class="hero" id="home">
  <div class="blobs" aria-hidden="true"><i></i><i></i><i></i></div>
  <div class="wrap hero__grid">
    <div class="hero__text">
      <p class="eyebrow">{e(U["rotate_pre"])}{rot}</p>
      <h1>{e(U["hero_title_pre"])}<span class="hl">{e(U["hero_title_mark"])}{underline}</span>{e(U["hero_title_post"])}</h1>
      <p class="hero__lead">{e(U["hero_lead"])}</p>
      <div class="btns">
        <a class="btn btn--wa" href="{wa}" target="_blank" rel="noopener">{ICONS["wa"]}{e(U["cta_primary"])}</a>
        <a class="btn btn--ghost" href="#work">{e(U["cta_secondary"])}{ICONS["arrow"]}</a>
      </div>
      <ul class="stats">{stats}</ul>
    </div>{visual}
  </div>
  <div class="wrap clients">
    <p>{e(U["clients_title"])}</p>
    <div class="marquee"><ul>{clients}</ul><ul aria-hidden="true">{clients}</ul></div>
  </div>
</section>'''

    # ---------- who it's for ----------
    aud = "".join(f'''
  <article class="aud rv" style="--ac:{ {"teachers": "#6d4aff", "clinics": "#e0457b"}.get(a["group"], "#e8890c") }">
    <div class="aud__ic">{icon(a["icon"])}</div>
    <h3>{e(a[lang]["title"])}</h3>
    <p class="aud__lead">{e(a[lang]["lead"])}</p>
    <ul class="ticks">{"".join(f"<li>{icon('check')}{e(x)}</li>" for x in a[lang]["points"])}</ul>
    <a class="aud__more" href="#work" data-go="{a["group"]}">{e(U["for_examples"])}{ICONS["arrow"]}</a>
  </article>''' for a in C["audiences"])
    services = f'''
<section class="sec" id="services">
  <div class="wrap">
    <div class="sec__head"><h2>{e(U["for_title"])}</h2><p>{e(U["for_lead"])}</p></div>
    <div class="auds">{aud}</div>
    {f'<div class="svc-links"><span>{e(LAND["ui"][lang]["services"])}:</span>' + "".join(f'<a href="{home}services/{k}/">{e(v[lang]["title"])}</a>' for k, v in LAND["services"].items()) + f'<a class="svc-links__all" href="{home}services/">{e(LAND["ui"][lang]["all_services"])}{ICONS["arrow"]}</a></div>' if LAND["services"] else ""}
  </div>
</section>'''

    # ---------- try your app ----------
    T = C["try"]
    tdef = T["types"]["teachers"][lang]
    # each type: its text for this language + the SVG for every tile, so app.js can swap them
    tdata = {k: {**v[lang], "icons": [MK_ICONS[i] for i in v.get("icons", [])], "row_icon": MK_ICONS.get(v.get("row_icon", ""), "")} for k, v in T["types"].items()}
    t0 = tdata["teachers"]
    ttypes = "".join(f'<button type="button" class="seg" data-type="{k}" aria-pressed="{str(k == "teachers").lower()}">{icon(v["icon"])}{e(U["groups"][k])}</button>' for k, v in T["types"].items())
    cnames = T.get("color_names", {}).get(lang, T["colors"])
    tcols = "".join(f'<button type="button" class="sw" data-color="{c}" style="--sw:{c}" aria-label="{e(cnames[i])}" title="{e(cnames[i])}" aria-pressed="{str(i == 0).lower()}"></button>' for i, c in enumerate(T["colors"]))
    tiles = "".join(f'<span class="mk__tile"><i>{mk_svg(t0["icons"][n])}</i>{e(x)}</span>' for n, x in enumerate(tdef["tiles"]))
    dname = tdef.get("name", U["try_default"])
    row = tdef.get("row", ["", "", ""])
    tryit = f'''
<section class="sec try" id="try">
  <div class="wrap try__grid">
    <div class="try__head rv">
      <p class="kick">{e(U["try_kicker"])}</p>
      <h2>{e(U["try_title"])}</h2>
      <p class="try__lead">{e(U["try_lead"])}</p>
    </div>
    <div class="try__form rv">
      <label class="fld"><span><i class="fld__n">1</i>{e(U["try_name"])}</span><input id="tryName" type="text" maxlength="32" placeholder="{e(U["try_name_ph"])}" autocomplete="organization"></label>
      <div class="fld"><span><i class="fld__n">2</i>{e(U["try_type"])}</span><div class="segs" role="group" aria-label="{e(U["try_type"])}">{ttypes}</div></div>
      <div class="fld"><span><i class="fld__n">3</i>{e(U["try_color"])}</span><div class="sws" role="group" aria-label="{e(U["try_color"])}">{tcols}</div></div>
      <div class="try__act">
        <a class="btn btn--wa btn--lg" id="tryCta" href="{wa}" target="_blank" rel="noopener" data-msg="{e(U["try_wa"])}" data-msg0="{e(U.get("try_wa_noname", U["try_wa"]))}" data-num="{SITE["whatsapp"]}">{ICONS["wa"]}{e(U["try_cta"])}</a>
        <p class="try__note">{e(U["try_note"])}</p>
      </div>
    </div>
    <div class="try__stage">
      <span class="live"><i></i>{e(U.get("try_live", "Live preview"))}</span>
      <div class="mk" id="mock" style="--mc:{T["colors"][0]}" aria-live="polite" data-types="{e(json.dumps(tdata, ensure_ascii=False))}" data-default="{e(dname)}" data-groups="{e(json.dumps(U["groups"], ensure_ascii=False))}">
        <div class="mk__screen" id="mkScreen">
          <div class="mk__status" dir="ltr" aria-hidden="true"><b>9:41</b><span class="mk__island"></span><span class="mk__sys">{MK_STATUS}</span></div>
          <div class="mk__top">
            <div class="mk__head"><span class="mk__logo" id="mkLogo">{e(mk_initial(dname))}</span><div class="mk__who"><small id="mkHi">{e(tdef["hi"])}</small><b id="mkName">{e(dname)}</b></div><span class="mk__bell" aria-hidden="true">{mk_svg(MK_ICONS["bell"])}</span></div>
          </div>
          <div class="mk__body">
            <div class="mk__card"><div class="mk__cardtop"><small id="mkCard">{e(tdef["card"])}</small><em id="mkChip">{e(tdef.get("chip", ""))}</em></div><strong id="mkVal">{e(tdef["value"])}</strong><div class="mk__bar"><i id="mkBar" style="width:{tdef["bar"]}%"></i></div></div>
            <div class="mk__label"><b>{e(U.get("try_sections", "Sections"))}</b><small>{e(U.get("try_all", "See all"))}</small></div>
            <div class="mk__tiles" id="mkTiles">{tiles}</div>
            <div class="mk__row"><i id="mkRowIc">{mk_svg(t0["row_icon"])}</i><span><b id="mkRowT">{e(row[0])}</b><small id="mkRowS">{e(row[1])}</small></span><em id="mkRowB">{e(row[2])}</em></div>
          </div>
          <div class="mk__nav" aria-hidden="true"><span class="on">{mk_svg(MK_ICONS["home"])}<b>{e(U.get("try_nav_home", "Home"))}</b></span><span>{mk_svg(MK_ICONS["grid"])}</span><span>{mk_svg(MK_ICONS["bell"])}</span><span>{mk_svg(MK_ICONS["user"])}</span></div>
          <span class="mk__home" aria-hidden="true"></span>
        </div>
      </div>
    </div>
  </div>
</section>'''

    # ---------- work ----------
    groups = list(U["groups"])
    cnt = {g: sum(GROUP.get(p["cat"], "business") == g for p in C["projects"]) for g in groups}
    chips = f'<button class="chip" type="button" data-g="all" aria-pressed="true">{e(U["filter_all"])}</button>'
    chips += "".join(f'<button class="chip" type="button" data-g="{g}" aria-pressed="false">{e(U["groups"][g])}</button>' for g in groups if cnt[g])
    cards, more = [], []
    for p in C["projects"]:
        P, M = p[lang], MEDIA.get(p["slug"], {})
        g = GROUP.get(p["cat"], "business")
        alt = P["name"]
        logo = M.get("icon") or M.get("site_icon")
        tile = (f'<img src="{A(logo)}" alt="" width="44" height="44" loading="lazy" decoding="async">' if logo else icon(p["icon"]))
        links = []
        if p["links"].get("play"): links.append(f'<a class="btn btn--sm" href="{p["links"]["play"]}" target="_blank" rel="noopener">{ICONS["play"]}{e(U["link_play"])}</a>')
        if p["links"].get("web"): links.append(f'<a class="btn btn--sm btn--ghost" href="{p["links"]["web"]}" target="_blank" rel="noopener">{ICONS["web"]}{e(U["link_web"])}</a>')
        if p["links"].get("video"): links.append(f'<a class="btn btn--sm btn--ghost" href="{p["links"]["video"]}" target="_blank" rel="noopener">{ICONS["video"]}{e(U["link_video"])}</a>')
        dl = f'<span class="dl">{ICONS["dl"]}{p["downloads"]} {e(U["downloads"])}</span>' if p.get("downloads") else ""
        if M.get("phone"):
            media = '<div class="media media--app">' + "".join(
                f'<img src="{A(s)}" alt="{e(alt)} — {k + 1}" width="540" height="960" loading="lazy" decoding="async">' for k, s in enumerate(M["phone"][:3])) + "</div>"
        elif M.get("shot"):
            media = f'<div class="media media--web"><img src="{A(M["shot"])}" alt="{e(alt)}" width="900" height="560" loading="lazy" decoding="async"></div>'
        else:
            more.append(f'<li class="more__it rv" data-g="{g}" style="--c:{p["color"]}"><span class="more__ic">{icon(p["icon"])}</span><div><h3>{e(P["name"])}</h3><p>{e(P["desc"])}</p></div></li>')
            continue
        cards.append(f'''
<article class="card rv" data-g="{g}" style="--c:{p["color"]}">
  {media}{dl}
  <div class="card__body">
    <div class="card__top"><span class="card__ic">{tile}</span><div><span class="tag">{e(U["groups"][g])}</span><h3><a class="card__title" href="{home}work/{p["slug"]}/">{e(P["name"])}</a></h3></div></div>
    <p>{e(P["desc"])}</p>
    <div class="card__links">{"".join(links)}<a class="card__more" href="{home}work/{p["slug"]}/">{e(U["details"])}{ICONS["arrow"]}</a></div>
  </div>
</article>''')
    work = f'''
<section class="sec sec--alt" id="work">
  <div class="wrap">
    <div class="sec__head"><h2>{e(U["work_title"])}</h2><p>{e(U["work_lead"])}</p></div>
    <div class="chips" role="group">{chips}</div>
    <div class="grid">{"".join(cards)}</div>
    <h3 class="more__h">{e(U["more_title"])}</h3>
    <ul class="more">{"".join(more)}</ul>
  </div>
</section>'''

    # ---------- process + why ----------
    steps = "".join(f'<li class="rv"><span class="num">{i + 1}</span><h3>{e(s[lang][0])}</h3><p>{e(s[lang][1])}</p></li>' for i, s in enumerate(C["steps"]))
    why = "".join(f'<li class="rv"><span class="why__ic">{icon(w["icon"])}</span><div><h3>{e(w[lang][0])}</h3><p>{e(w[lang][1])}</p></div></li>' for w in C["why"])
    process = f'''
<section class="sec" id="process">
  <div class="wrap">
    <div class="sec__head"><h2>{e(U["process_title"])}</h2><p>{e(U["process_lead"])}</p></div>
    <ol class="steps" data-line>{steps}</ol>
    <div class="why">
      <h2>{e(U["why_title"])}</h2>
      <ul>{why}</ul>
    </div>
  </div>
</section>'''

    # ---------- about ----------
    about = f'''
<section class="sec sec--alt" id="about">
  <div class="wrap about rv">
    <img class="about__pic" src="{A("assets/michael-adel.webp")}" alt="{e(U["photo_alt"])}" width="640" height="800" loading="lazy" decoding="async">
    <div>
      <h2>{e(U["about_title"])}</h2>
      <p>{e(U["about_body"])}</p>
      <ul class="ticks">{"".join(f"<li>{icon('check')}{e(x)}</li>" for x in U["about_points"])}</ul>
      <a class="aud__more about__more" href="{home}about/">{e(U["about_link"])}{ICONS["arrow"]}</a>
    </div>
  </div>
</section>'''

    # ---------- faq ----------
    qa = "".join(f'<details class="rv"><summary>{e(q[lang][0])}<span class="pm" aria-hidden="true"></span></summary><p>{e(q[lang][1])}</p></details>' for q in C["faq"])
    faq = f'''
<section class="sec" id="faq">
  <div class="wrap faq">
    <div class="sec__head"><h2>{e(U["faq_title"])}</h2></div>
    <div class="faq__list">{qa}</div>
  </div>
</section>'''

    # ---------- contact ----------
    city_by_name = {v[lang]["name"]: k for k, v in LAND["cities"].items()}
    areas = "".join(f'<li><a href="{home}hire/{city_by_name[a]}/">{e(a)}</a></li>' if a in city_by_name else f"<li>{e(a)}</li>" for a in C["areas"][lang])
    contact = f'''
<section class="sec" id="contact">
  <div class="wrap">
    <div class="cta rv">
      <div class="cta__deco" aria-hidden="true"><i></i><i></i><i></i></div>
      <h2>{e(U["contact_title"])}</h2>
      <p>{e(U["contact_lead"])}</p>
      <div class="btns">
        <a class="btn btn--wa btn--lg" href="{wa}" target="_blank" rel="noopener">{ICONS["wa"]}{e(U["contact_whatsapp"])}</a>
        <a class="btn btn--light btn--lg" href="mailto:{SITE["email"]}">{ICONS["mail"]}{e(U["contact_email"])}</a>
      </div>
      <p class="cta__phone" dir="ltr">{e(SITE["phone"])}</p>
      <div class="areas"><span>{e(U["areas_title"])}</span><ul>{areas}</ul></div>
    </div>
  </div>
</section>'''

    blog = ""
    if lang == "ar" and ARTICLES:
        blog = f'''
<section class="sec" id="blog">
  <div class="wrap">
    <div class="sec__head"><h2>{e(U["blog_title"])}</h2><p>{e(U["blog_lead"])}</p></div>
    <div class="posts">{"".join(post_card(a) for a in ARTICLES[:3])}</div>
  </div>
</section>'''
    return page(lang, "\n".join([hero, services, tryit, work, process, about, blog, faq, contact]))


def inline(t):
    """Escape text, then turn [label](url) into links."""
    import re
    return re.sub(r"\[([^\]]+)\]\(([^)\s]+)\)",
                  lambda m: f'<a href="{m.group(2)}"' + (' target="_blank" rel="noopener"' if m.group(2).startswith("http") else "") + f'>{m.group(1)}</a>', e(t))


def plain(t):
    import re
    return re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", t)


def post_card(a):
    U = C["ui"]["ar"]
    return f'''<a class="post rv" href="/ar/blog/{a["slug"]}/" style="--ac:{a["color"]}">
  <span class="post__ic">{icon(a["icon"])}</span>
  <h3>{e(a["title"])}</h3>
  <p>{e(a["desc"])}</p>
  <span class="post__meta">{a["minutes"]} {e(U["minutes"])}<b>{e(U["read_more"])}{ICONS["arrow"]}</b></span>
</a>'''


def blog_index():
    U = C["ui"]["ar"]
    path = "blog/"
    main = f'''
<section class="sec pj">
  <div class="wrap">
    <nav class="crumbs" aria-label="Breadcrumb"><a href="/ar/">{e(U["home"])}</a><span>/</span><span aria-current="page">{e(U["nav"]["blog"])}</span></nav>
    <h1>{e(U["blog_title"])}</h1>
    <p class="pj__lead">{e(U["blog_lead"])}</p>
    <div class="posts">{"".join(post_card(a) for a in ARTICLES)}</div>
  </div>
</section>'''
    url = page_url("ar") + path
    ld = json.dumps({"@context": "https://schema.org", "@graph": [
        {"@type": "Blog", "@id": url, "url": url, "name": U["blog_title"], "inLanguage": "ar", "author": {"@id": f"{BASE}/#person"},
         "blogPost": [{"@type": "BlogPosting", "headline": a["title"], "url": f"{url}{a['slug']}/", "datePublished": a["date"]} for a in ARTICLES]},
        crumbs("ar", [(U["home"], page_url("ar")), (U["nav"]["blog"], url)])]}, ensure_ascii=False, indent=1)
    return page("ar", main, path, single=True, title=U["blog_page_title"], desc=U["blog_page_desc"], ld=ld)


def article_page(a):
    U, wa = C["ui"]["ar"], wa_link("ar")
    path = f"blog/{a['slug']}/"
    out = []
    for kind, val in a["body"]:
        if kind == "h2": out.append(f"<h2>{e(val)}</h2>")
        elif kind == "p": out.append(f"<p>{inline(val)}</p>")
        elif kind == "ul": out.append('<ul class="ticks">' + "".join(f"<li>{icon('check')}<span>{inline(x)}</span></li>" for x in val) + "</ul>")
        elif kind == "ol": out.append('<ol class="art__ol">' + "".join(f"<li>{inline(x)}</li>" for x in val) + "</ol>")
        elif kind == "code": out.append(f'<pre class="art__code" dir="ltr"><code>{e(val)}</code></pre>')
        elif kind == "h3": out.append(f"<h3>{e(val)}</h3>")
        elif kind == "tip": out.append(f'<aside class="art__tip">{icon("star")}<p>{inline(val)}</p></aside>')
    qa = "".join(f'<details><summary>{e(q)}<span class="pm" aria-hidden="true"></span></summary><p>{e(x)}</p></details>' for q, x in a.get("faq", []))
    v = a.get("video")
    vid_html = vid_ld = ""
    if v:
        watch = f"https://www.youtube.com/watch?v={v['id']}"
        thumb = f"https://i.ytimg.com/vi/{v['id']}/hqdefault.jpg"
        vid_html = f'''<figure class="art__vid">
      <a class="vid" href="{watch}" data-yt="{v['id']}" target="_blank" rel="noopener" aria-label="{e("شغّل الفيديو: " + v["title"])}">
        <img src="{thumb}" alt="" width="480" height="360" loading="lazy" decoding="async">
        <span class="vid__play" aria-hidden="true"><svg viewBox="0 0 24 24" fill="currentColor"><path d="M8 5.5v13l11-6.5z"/></svg></span>
      </a>
      <figcaption>{ICONS["youtube"]}<span>الشرح بالفيديو على قناتي: <a href="{watch}" target="_blank" rel="noopener">{e(v["title"])}</a></span></figcaption>
    </figure>'''
        vid_ld = {"@type": "VideoObject", "@id": page_url("ar") + path + "#video", "name": v["title"], "description": a["desc"], "inLanguage": "ar",
                  "thumbnailUrl": thumb, "uploadDate": v["date"], "duration": v["duration"],
                  "embedUrl": f"https://www.youtube-nocookie.com/embed/{v['id']}", "contentUrl": watch, "author": {"@id": f"{BASE}/#person"}}
    others = [x for x in ARTICLES if x is not a]
    main = f'''
<article class="sec pj art">
  <div class="wrap art__wrap">
    <nav class="crumbs" aria-label="Breadcrumb"><a href="/ar/">{e(U["home"])}</a><span>/</span><a href="/ar/blog/">{e(U["nav"]["blog"])}</a><span>/</span><span aria-current="page">{e(a["title"])}</span></nav>
    <h1>{e(a["title"])}</h1>
    <p class="pj__lead">{e(a["desc"])}</p>
    <a class="art__by" href="/ar/about/"><img src="{A("assets/michael-adel.webp")}" alt="" width="44" height="44"><span><small>{e(U["by"])}</small><b>{e(SITE["name"]["ar"])}</b></span><span class="art__date"><time datetime="{a["date"]}">{a["date"]}</time> · {a["minutes"]} {e(U["minutes"])}</span></a>
    {vid_html}
    <div class="art__body">{"".join(out)}</div>
    {f'<h2 class="pj__h">{e(U["art_faq"])}</h2><div class="faq__list">{qa}</div>' if qa else ""}
    <div class="cta pj__cta">
      <div class="cta__deco" aria-hidden="true"><i></i><i></i><i></i></div>
      <h2>{e(U["art_cta_t"])}</h2>
      <p>{e(U["art_cta_l"])}</p>
      <div class="btns"><a class="btn btn--wa btn--lg" href="{wa}" target="_blank" rel="noopener">{ICONS["wa"]}{e(U["contact_whatsapp"])}</a></div>
    </div>
    {f'<h2 class="pj__h">{e(U["all_articles"])}</h2><div class="posts">' + "".join(post_card(x) for x in others) + "</div>" if others else ""}
  </div>
</article>'''
    url = page_url("ar") + path
    ld = json.dumps({"@context": "https://schema.org", "@graph": [
        {"@type": "BlogPosting", "@id": url + "#article", "mainEntityOfPage": url, "headline": a["title"], "description": a["desc"],
         "inLanguage": "ar", "datePublished": a["date"], "dateModified": a["date"], "image": f"{BASE}/assets/og.jpg",
         "author": {"@type": "Person", "@id": f"{BASE}/#person", "name": SITE["name"]["en"], "url": page_url("ar") + "about/"},
         "publisher": {"@id": f"{BASE}/#person"}, "isPartOf": {"@id": page_url("ar") + "blog/"}},
        *([vid_ld] if vid_ld else []),
        *([{"@type": "FAQPage", "@id": url + "#faq", "inLanguage": "ar", "mainEntity": [
            {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": x}} for q, x in a["faq"]]}] if a.get("faq") else []),
        {"@type": "Person", "@id": f"{BASE}/#person", "name": SITE["name"]["en"], "alternateName": SITE["name"]["ar"], "url": BASE + "/",
         "image": f"{BASE}/assets/michael-adel.jpg", "sameAs": [v for v in SITE["links"].values() if v]},
        crumbs("ar", [(U["home"], page_url("ar")), (U["nav"]["blog"], page_url("ar") + "blog/"), (a["title"], url)])]}, ensure_ascii=False, indent=1)
    return page("ar", main, path, single=True, title=a["title"] + " | مايكل عادل", desc=a["desc"], ld=ld, og_type="article")


def has_page(p):
    M = MEDIA.get(p["slug"], {})
    return bool(M.get("phone") or M.get("shot"))


def features(desc):
    import re
    body = desc.split(":", 1)[1] if ":" in desc else desc
    items = [x.strip(" .،") for x in re.split(r"[,،]| — | – ", body)]
    items = [x[0].upper() + x[1:] if x and x[0].isascii() else x for x in items if len(x) > 2]
    return items if len(items) >= 2 else []


def crumbs(lang, items):
    return {"@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": i + 1, "name": n, "item": u} for i, (n, u) in enumerate(items)]}


def project_page(lang, p):
    U, P, M = C["ui"][lang], p[lang], MEDIA.get(p["slug"], {})
    home, wa = home_of(lang), wa_link(lang)
    path = f"work/{p['slug']}/"
    g = GROUP.get(p["cat"], "business")
    logo = M.get("icon") or M.get("site_icon")
    tile = f'<img src="{A(logo)}" alt="" width="64" height="64">' if logo else icon(p["icon"])
    links = []
    if p["links"].get("play"): links.append(f'<a class="btn" href="{p["links"]["play"]}" target="_blank" rel="noopener">{ICONS["play"]}{e(U["link_play"])}</a>')
    if p["links"].get("web"): links.append(f'<a class="btn btn--ghost" href="{p["links"]["web"]}" target="_blank" rel="noopener">{ICONS["web"]}{e(U["link_web"])}</a>')
    feats = features(P["desc"])
    plats = "، ".join(U["platforms"].get(x, x) for x in p["platforms"]) if lang == "ar" else ", ".join(U["platforms"].get(x, x) for x in p["platforms"])
    facts = [(U["proj_group"], U["groups"][g]), (U["proj_platforms"], plats)]
    if p.get("downloads"): facts.append((U["downloads"].capitalize(), p["downloads"] + " · Google Play"))
    shots = ""
    if M.get("full") or M.get("shot"):
        shots += f'<figure class="pj__web"><div class="browser"><div class="browser__bar"><i></i><i></i><i></i></div><img src="{A(M.get("full") or M["shot"])}" alt="{e(P["name"])} — {e(U["link_web"])}" width="900" height="560" loading="lazy" decoding="async"></div></figure>'
    if M.get("phone"):
        shots += '<div class="pj__phones">' + "".join(f'<img src="{A(x)}" alt="{e(P["name"])} — {k + 1}" width="540" height="960" loading="lazy" decoding="async">' for k, x in enumerate(M["phone"])) + "</div>"
    rel = [q for q in C["projects"] if q is not p and has_page(q) and GROUP.get(q["cat"], "business") == g][:3]
    rel_html = "".join(f'<a class="rel" href="{home}work/{q["slug"]}/" style="--c:{q["color"]}"><span class="more__ic">{icon(q["icon"])}</span><span><b>{e(q[lang]["name"])}</b><small>{e(U["groups"][g])}</small></span></a>' for q in rel)
    main = f'''
<section class="sec pj">
  <div class="wrap">
    <nav class="crumbs" aria-label="Breadcrumb"><a href="{home}">{e(U["home"])}</a><span>/</span><a href="{home}#work">{e(U["work_crumb"])}</a><span>/</span><span aria-current="page">{e(P["name"])}</span></nav>
    <div class="pj__head" style="--c:{p["color"]}">
      <span class="pj__ic">{tile}</span>
      <div>
        <span class="tag">{e(U["groups"][g])}</span>
        <h1>{e(P["name"])}</h1>
      </div>
    </div>
    <p class="pj__lead">{e(P["desc"])}</p>
    <div class="btns">{"".join(links)}</div>
    <dl class="pj__facts">{"".join(f"<div><dt>{e(k)}</dt><dd>{e(v)}</dd></div>" for k, v in facts)}</dl>
    {f'<h2 class="pj__h">{e(U["proj_features"])}</h2><ul class="ticks pj__feats">' + "".join(f"<li>{icon('check')}{e(x)}</li>" for x in feats) + "</ul>" if feats else ""}
    <h2 class="pj__h">{e(U["screens"])}</h2>
    <div class="pj__shots">{shots}</div>
    {f'<h2 class="pj__h">{e(U["related"])}</h2><div class="rels">{rel_html}</div>' if rel_html else ""}
    <div class="cta pj__cta">
      <div class="cta__deco" aria-hidden="true"><i></i><i></i><i></i></div>
      <h2>{e(U["proj_cta_t"])}</h2>
      <p>{e(U["proj_cta_l"])}</p>
      <div class="btns"><a class="btn btn--wa btn--lg" href="{wa}" target="_blank" rel="noopener">{ICONS["wa"]}{e(U["contact_whatsapp"])}</a></div>
    </div>
  </div>
</section>'''
    url = page_url(lang) + path
    is_app = "Android" in p["platforms"]
    item = {"@type": "SoftwareApplication" if is_app else "WebSite", "@id": url + "#project",
            "name": P["name"], "description": P["desc"], "inLanguage": lang,
            "image": f"{BASE}/{M['phone'][0] if M.get('phone') else M['shot']}",
            "creator": {"@id": f"{BASE}/#person"}, "author": {"@id": f"{BASE}/#person"},
            **({"operatingSystem": "Android", "applicationCategory": "EducationalApplication" if p["cat"] == "education" else "BusinessApplication",
                "offers": {"@type": "Offer", "price": "0", "priceCurrency": "EGP"}} if is_app else {}),
            "sameAs": [v for k, v in p["links"].items() if v]}
    ld = json.dumps({"@context": "https://schema.org", "@graph": [
        {"@type": "WebPage", "@id": url, "url": url, "name": P["name"], "inLanguage": lang, "about": {"@id": url + "#project"},
         "isPartOf": {"@id": f"{BASE}/#website"}, "author": {"@id": f"{BASE}/#person"}},
        item,
        {"@type": "Person", "@id": f"{BASE}/#person", "name": SITE["name"]["en"], "url": BASE + "/", "sameAs": [v for v in SITE["links"].values() if v]},
        crumbs(lang, [(U["home"], page_url(lang)), (U["work_crumb"], page_url(lang) + "#work"), (P["name"], url)])]}, ensure_ascii=False, indent=1)
    sfx = " | مشروع من أعمال مايكل عادل" if lang == "ar" else " | Project by Michael Adel, app developer"
    desc = P["desc"] if len(P["desc"]) <= 158 else P["desc"][:155].rsplit(" ", 1)[0] + "…"
    return page(lang, main, path, title=P["name"] + sfx, desc=desc, ld=ld, og_type="article")


def about_page(lang):
    U, home, wa = C["ui"][lang], home_of(lang), wa_link(lang)
    path = "about/"
    steps = "".join(f'<li><span class="when">{e(t[lang]["when"])}</span><h3>{e(t[lang]["title"])}</h3><p>{e(t[lang]["org"])}</p></li>' for t in C["timeline"])
    svc = "".join(f'<li><h3>{e(s[lang]["title"])}</h3><p>{e(s[lang]["body"])}</p></li>' for s in C["services"])
    work = "".join(f'<a class="rel" href="{home}work/{q["slug"]}/" style="--c:{q["color"]}"><span class="more__ic">{icon(q["icon"])}</span><span><b>{e(q[lang]["name"])}</b><small>{e(U["groups"][GROUP.get(q["cat"], "business")])}</small></span></a>' for q in C["projects"] if has_page(q))
    names = {"linkedin": "LinkedIn", "github": "GitHub", "youtube": "YouTube"}
    social = "".join(f'<a class="btn btn--ghost btn--sm" href="{v}" target="_blank" rel="noopener me">{ICONS[k]}{names[k]}</a>' for k, v in SITE["links"].items() if v)
    main = f'''
<section class="sec pj ab">
  <div class="wrap">
    <nav class="crumbs" aria-label="Breadcrumb"><a href="{home}">{e(U["home"])}</a><span>/</span><span aria-current="page">{e(U["about_title"])}</span></nav>
    <div class="ab__top">
      <img class="about__pic" src="{A("assets/michael-adel.webp")}" alt="{e(U["photo_alt"])}" width="640" height="800">
      <div>
        <h1>{e(U["about_h1"])}</h1>
        <p class="pj__lead">{e(U["about_body"])}</p>
        <ul class="ticks">{"".join(f"<li>{icon('check')}{e(x)}</li>" for x in U["about_points"])}</ul>
        <div class="btns"><a class="btn btn--wa" href="{wa}" target="_blank" rel="noopener">{ICONS["wa"]}{e(U["cta_primary"])}</a><a class="btn btn--ghost" href="{home}#work">{e(U["cta_secondary"])}{ICONS["arrow"]}</a></div>
      </div>
    </div>
    <h2 class="pj__h">{e(U["journey"])}</h2>
    <ol class="tl">{steps}</ol>
    <h2 class="pj__h">{e(U["what_i_do"])}</h2>
    <ul class="ab__svc">{svc}</ul>
    <h2 class="pj__h">{e(U["work_title"])}</h2>
    <div class="rels">{work}</div>
    <h2 class="pj__h">{e(U["find_me"])}</h2>
    <div class="btns ab__social"><a class="btn btn--ghost btn--sm" href="mailto:{SITE["email"]}">{ICONS["mail"]}{e(SITE["email"])}</a>{social}</div>
  </div>
</section>'''
    url = page_url(lang) + path
    person = json.loads(schema(lang))["@graph"][0]
    ld = json.dumps({"@context": "https://schema.org", "@graph": [
        {"@type": "ProfilePage", "@id": url, "url": url, "name": U["about_page_title"], "inLanguage": lang,
         "mainEntity": {"@id": f"{BASE}/#person"}, "isPartOf": {"@id": f"{BASE}/#website"}},
        person, crumbs(lang, [(U["home"], page_url(lang)), (U["about_title"], url)])]}, ensure_ascii=False, indent=1)
    return page(lang, main, path, title=U["about_page_title"], desc=U["about_page_desc"], ld=ld)


# ================================================================ services & cities
def svc_order():
    """Landing-page slugs in the same order as content.json services."""
    return list(LAND.get("services", {}))


def faq_ld(url, lang, pairs):
    return {"@type": "FAQPage", "@id": url + "#faq", "inLanguage": lang, "mainEntity": [
        {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in pairs]}


def faq_block(pairs):
    return '<div class="faq__list">' + "".join(
        f'<details><summary>{e(q)}<span class="pm" aria-hidden="true"></span></summary><p>{e(a)}</p></details>' for q, a in pairs) + "</div>"


def rel_card(lang, q):
    U = C["ui"][lang]
    return (f'<a class="rel" href="{home_of(lang)}work/{q["slug"]}/" style="--c:{q["color"]}"><span class="more__ic">{icon(q["icon"])}</span>'
            f'<span><b>{e(q[lang]["name"])}</b><small>{e(U["groups"][GROUP.get(q["cat"], "business")])}</small></span></a>')


def svc_cards(lang, skip=None):
    home = home_of(lang)
    return '<div class="svcs">' + "".join(f'''
<a class="svc rv" href="{home}services/{k}/">
  <span class="svc__ic">{icon(v["icon"])}</span>
  <h3>{e(v[lang]["title"])}</h3>
  <p>{e(v[lang]["desc"])}</p>
  <span class="svc__go">{e(LAND["ui"][lang]["learn_more"])}{ICONS["arrow"]}</span>
</a>''' for k, v in LAND["services"].items() if k != skip) + "</div>"


def city_chips(lang, skip=None):
    home = home_of(lang)
    return '<ul class="cities">' + "".join(
        f'<li><a href="{home}hire/{k}/">{e(v[lang]["name"])}</a></li>' for k, v in LAND["cities"].items() if k != skip) + "</ul>"


def wa_text_link(text):
    return f"https://wa.me/{SITE['whatsapp']}?text={quote(text)}"


def cta_box(lang, wa, title=None, lead=None):
    U = C["ui"][lang]
    return f'''<div class="cta pj__cta">
      <div class="cta__deco" aria-hidden="true"><i></i><i></i><i></i></div>
      <h2>{e(title or U["contact_title"])}</h2>
      <p>{e(lead or U["contact_lead"])}</p>
      <div class="btns"><a class="btn btn--wa btn--lg" href="{wa}" target="_blank" rel="noopener">{ICONS["wa"]}{e(U["contact_whatsapp"])}</a>
      <a class="btn btn--light btn--lg" href="mailto:{SITE["email"]}">{ICONS["mail"]}{e(U["contact_email"])}</a></div>
    </div>'''


# icons drawn inside the phone mockup of the "try your app" section (24×24, stroked)
MK_ICONS = {
    "play": '<path d="M7 4.5v15l12-7.5z"/>',
    "exam": '<rect x="8" y="2.5" width="8" height="4" rx="1"/><path d="M16 4.5h2a2 2 0 0 1 2 2V20a2 2 0 0 1-2 2H6a2 2 0 0 1-2-2V6.5a2 2 0 0 1 2-2h2"/><path d="m9 14 2 2 4-4"/>',
    "chart": '<path d="M3 3v18h18"/><path d="m7 15 4-4 3 3 6-6"/>',
    "card": '<rect x="2.5" y="5" width="19" height="14" rx="2.5"/><path d="M2.5 10h19M6.5 15h4"/>',
    "calendar": '<rect x="3" y="4.5" width="18" height="17" rx="2.5"/><path d="M16 2.5v4M8 2.5v4M3 10h18"/>',
    "chat": '<path d="M21 14.5a2 2 0 0 1-2 2H8l-5 4.5V5a2 2 0 0 1 2-2h14a2 2 0 0 1 2 2z"/>',
    "clock": '<circle cx="12" cy="12" r="9"/><path d="M12 7v5l3.5 2"/>',
    "heart": '<path d="M19.5 13.6C21 12.1 22 10.6 22 8.5A5.5 5.5 0 0 0 16.5 3c-1.8 0-3 .5-4.5 2-1.5-1.5-2.7-2-4.5-2A5.5 5.5 0 0 0 2 8.5c0 2.1 1 3.6 2.5 5.1L12 21z"/>',
    "users": '<path d="M16 21v-2a4 4 0 0 0-4-4H6a4 4 0 0 0-4 4v2"/><circle cx="9" cy="7" r="4"/><path d="M22 21v-2a4 4 0 0 0-3-3.9M16 3.1a4 4 0 0 1 0 7.8"/>',
    "file": '<path d="M14 2.5H6.5a2 2 0 0 0-2 2v15a2 2 0 0 0 2 2h11a2 2 0 0 0 2-2V8z"/><path d="M14 2.5V8h5.5M15.5 13h-7M15.5 17h-7"/>',
    "box": '<path d="M21 7.5 12 3 3 7.5v9l9 4.5 9-4.5z"/><path d="m3 7.5 9 4.5 9-4.5M12 12v9"/>',
    "bell": '<path d="M6 8.5a6 6 0 0 1 12 0c0 6.5 2.5 8.5 2.5 8.5h-17S6 15 6 8.5"/><path d="M10.3 20.5a2 2 0 0 0 3.4 0"/>',
    "home": '<path d="m3 10.5 9-7 9 7V20a1.5 1.5 0 0 1-1.5 1.5H15v-6H9v6H4.5A1.5 1.5 0 0 1 3 20z"/>',
    "grid": '<rect x="3.5" y="3.5" width="7" height="7" rx="1.5"/><rect x="13.5" y="3.5" width="7" height="7" rx="1.5"/><rect x="3.5" y="13.5" width="7" height="7" rx="1.5"/><rect x="13.5" y="13.5" width="7" height="7" rx="1.5"/>',
    "user": '<circle cx="12" cy="8" r="4"/><path d="M4 21a8 8 0 0 1 16 0"/>',
}
MK_STATUS = ('<svg viewBox="0 0 18 12" fill="currentColor"><rect x="0" y="8" width="3" height="4" rx="1"/><rect x="5" y="5.5" width="3" height="6.5" rx="1"/><rect x="10" y="3" width="3" height="9" rx="1"/><rect x="15" y="0" width="3" height="12" rx="1"/></svg>'
             '<svg viewBox="0 0 16 12" fill="currentColor"><path d="M8 2.2c2.4 0 4.6.9 6.3 2.5l1.2-1.3A10.6 10.6 0 0 0 8 .4C5.2.4 2.5 1.5.5 3.4l1.2 1.3A9 9 0 0 1 8 2.2Zm0 3.6c1.4 0 2.7.5 3.7 1.4L13 5.9A7.3 7.3 0 0 0 8 4a7.3 7.3 0 0 0-5 1.9l1.3 1.3c1-.9 2.3-1.4 3.7-1.4Zm0 3.5c-.6 0-1.2.2-1.6.6L8 11.6l1.6-1.7c-.4-.4-1-.6-1.6-.6Z"/></svg>'
             '<svg viewBox="0 0 27 12"><rect x=".5" y=".5" width="22" height="11" rx="3.5" fill="none" stroke="currentColor" opacity=".45"/><rect x="2.5" y="2.5" width="16" height="7" rx="2" fill="currentColor"/><path d="M24.5 4v4c.8-.3 1.5-1 1.5-2s-.7-1.7-1.5-2Z" fill="currentColor" opacity=".5"/></svg>')


def mk_svg(paths):
    return f'<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">{paths}</svg>'


def mk_initial(n):
    """Same rule as app.js: skip titles (Mr., Dr., مستر, عيادة ...) and a leading ال."""
    import re
    words = [w for w in n.split() if not re.fullmatch(r"(mr|mrs|ms|dr|eng|مستر|مس|د|دكتور|م|أ|عيادة|معرض|شركة|مكتب|صيدلية)[./]?", w, re.I)]
    w = re.sub(r"^ال(?=..)", "", words[0] if words else n)
    return w[:1] or "★"


def not_found_page():
    """Bilingual 404: GitHub Pages serves /404.html for any missing path."""
    main = f'''
<section class="sec pj">
  <div class="wrap">
    <h1>Page not found<br><span lang="ar" dir="rtl">الصفحة مش موجودة</span></h1>
    <p class="pj__lead">The link may be old or mistyped.<br><span lang="ar" dir="rtl">ممكن اللينك قديم أو فيه غلطة.</span></p>
    <div class="btns">
      <a class="btn btn--lg" href="/">Home</a>
      <a class="btn btn--ghost btn--lg" href="/ar/" lang="ar">الصفحة الرئيسية</a>
      <a class="btn btn--ghost btn--lg" href="/services/">Services</a>
      <a class="btn btn--ghost btn--lg" href="/ar/blog/" lang="ar">المقالات</a>
    </div>
  </div>
</section>'''
    html = page("en", main, "404/", single=True, title="Page not found | Michael Adel", desc="This page does not exist. Go to the home page, services or articles.")
    html = html.replace('<meta name="robots" content="index, follow, max-image-preview:large">', '<meta name="robots" content="noindex">')
    import re
    return re.sub(r'<link rel="canonical"[^>]*>\n?', "", html)


def services_index(lang):
    U, L = C["ui"][lang], LAND["ui"][lang]
    home, path = home_of(lang), "services/"
    main = f'''
<section class="sec pj">
  <div class="wrap">
    <nav class="crumbs" aria-label="Breadcrumb"><a href="{home}">{e(U["home"])}</a><span>/</span><span aria-current="page">{e(L["services"])}</span></nav>
    <h1>{e(L["services_h1"])}</h1>
    <p class="pj__lead">{e(L["services_lead"])}</p>
    {svc_cards(lang)}
    <h2 class="pj__h">{e(L["cities"])}</h2>
    {city_chips(lang)}
    {cta_box(lang, wa_link(lang))}
  </div>
</section>'''
    url = page_url(lang) + path
    ld = json.dumps({"@context": "https://schema.org", "@graph": [
        {"@type": "CollectionPage", "@id": url, "url": url, "name": L["services_h1"], "inLanguage": lang,
         "hasPart": [{"@type": "Service", "name": v[lang]["title"], "url": f"{url}{k}/"} for k, v in LAND["services"].items()]},
        crumbs(lang, [(U["home"], page_url(lang)), (L["services"], url)])]}, ensure_ascii=False, indent=1)
    sfx = " | مايكل عادل" if lang == "ar" else " | Michael Adel"
    return page(lang, main, path, title=L["services_h1"] + sfx, desc=L["services_desc"], ld=ld)


def service_page(lang, slug):
    U, L, S = C["ui"][lang], LAND["ui"][lang], LAND["services"][slug]
    s, home, path = S[lang], home_of(lang), f"services/{slug}/"
    wa = wa_text_link(s["title"] + " — " + U["wa_text"])
    proj = {p["slug"]: p for p in C["projects"]}
    rel = [proj[x] for x in S["related"] if x in proj and has_page(proj[x])]
    steps = "".join(f'<li class="rv"><span class="num">{i + 1}</span><h3>{e(x[lang][0])}</h3><p>{e(x[lang][1])}</p></li>' for i, x in enumerate(C["steps"]))
    main = f'''
<section class="sec pj">
  <div class="wrap">
    <nav class="crumbs" aria-label="Breadcrumb"><a href="{home}">{e(U["home"])}</a><span>/</span><a href="{home}services/">{e(L["services"])}</a><span>/</span><span aria-current="page">{e(s["title"])}</span></nav>
    <div class="pj__head" style="--c:var(--pri)"><span class="pj__ic">{icon(S["icon"])}</span><h1>{e(s["h1"])}</h1></div>
    <p class="pj__lead">{e(s["intro"])}</p>
    <div class="btns"><a class="btn btn--wa" href="{wa}" target="_blank" rel="noopener">{ICONS["wa"]}{e(L["service_cta"])}</a>{f'<a class="btn btn--ghost" href="#examples">{e(L["examples"])}{ICONS["arrow"]}</a>' if rel else ""}</div>
    <h2 class="pj__h">{e(L["deliverables"])}</h2>
    <ul class="ticks pj__feats">{"".join(f"<li>{icon('check')}{e(x)}</li>" for x in s["deliverables"])}</ul>
    {f'<h2 class="pj__h" id="examples">{e(L["examples"])}</h2><div class="rels">' + "".join(rel_card(lang, q) for q in rel) + "</div>" if rel else ""}
    <h2 class="pj__h">{e(U["process_title"])}</h2>
    <ol class="steps" data-line>{steps}</ol>
    <h2 class="pj__h">{e(L["faq"])}</h2>
    {faq_block(s["faq"])}
    <h2 class="pj__h">{e(L["other_services"])}</h2>
    {svc_cards(lang, skip=slug)}
    <h2 class="pj__h">{e(L["cities"])}</h2>
    {city_chips(lang)}
    {cta_box(lang, wa)}
  </div>
</section>'''
    url = page_url(lang) + path
    ld = json.dumps({"@context": "https://schema.org", "@graph": [
        {"@type": "Service", "@id": url + "#service", "url": url, "name": s["title"], "description": s["desc"],
         "serviceType": S["en"]["title"], "inLanguage": lang, "provider": {"@id": f"{BASE}/#person"},
         "areaServed": [{"@type": "Place", "name": a} for a in C["areas"]["en"]]},
        faq_ld(url, lang, s["faq"]),
        {"@type": "Person", "@id": f"{BASE}/#person", "name": SITE["name"]["en"], "alternateName": SITE["name"]["ar"], "url": BASE + "/"},
        crumbs(lang, [(U["home"], page_url(lang)), (L["services"], page_url(lang) + "services/"), (s["title"], url)])]}, ensure_ascii=False, indent=1)
    sfx = " | مايكل عادل" if lang == "ar" else " | Michael Adel"
    return page(lang, main, path, title=s["h1"] + sfx, desc=s["desc"], ld=ld)


FEATURED = ["el-hawy", "my-network", "dr-mena-fawzy", "kyrillos-kased", "dahab", "elmnasa"]


def city_page(lang, slug):
    U, L = C["ui"][lang], LAND["ui"][lang]
    c, common = LAND["cities"][slug][lang], LAND["city_common"][lang]
    home, path = home_of(lang), f"hire/{slug}/"
    wa = wa_text_link(c["h1"] + " — " + U["wa_text"])
    q0 = f"بتشتغل مع عملاء في {c['name']}؟" if lang == "ar" else f"Do you work with clients in {c['name']}?"
    faq = [(q0, c["intro"])] + [tuple(x) for x in common["faq"]]
    proj = {p["slug"]: p for p in C["projects"]}
    work = "".join(rel_card(lang, proj[x]) for x in FEATURED if x in proj and has_page(proj[x]))
    main = f'''
<section class="sec pj">
  <div class="wrap">
    <nav class="crumbs" aria-label="Breadcrumb"><a href="{home}">{e(U["home"])}</a><span>/</span><a href="{home}services/">{e(L["services"])}</a><span>/</span><span aria-current="page">{e(c["name"])}</span></nav>
    <span class="tag">{e(L["areas_kicker"])} {e(c["name"])}</span>
    <h1>{e(c["h1"])}</h1>
    <p class="pj__lead">{e(c["intro"])}</p>
    <div class="btns"><a class="btn btn--wa" href="{wa}" target="_blank" rel="noopener">{ICONS["wa"]}{e(U["cta_primary"])}</a><a class="btn btn--ghost" href="{home}#work">{e(U["cta_secondary"])}{ICONS["arrow"]}</a></div>
    <h2 class="pj__h">{e(L["city_why"])}</h2>
    <ul class="ticks pj__feats">{"".join(f"<li>{icon('check')}{e(x)}</li>" for x in common["why"])}</ul>
    <h2 class="pj__h">{e(L["city_services"])}</h2>
    {svc_cards(lang)}
    <h2 class="pj__h">{e(L["examples"])}</h2>
    <div class="rels">{work}</div>
    <h2 class="pj__h">{e(L["faq"])}</h2>
    {faq_block(faq)}
    <h2 class="pj__h">{e(L["cities"])}</h2>
    {city_chips(lang, skip=slug)}
    {cta_box(lang, wa)}
  </div>
</section>'''
    url = page_url(lang) + path
    ld = json.dumps({"@context": "https://schema.org", "@graph": [
        {"@type": "ProfessionalService", "@id": url + "#service", "url": url, "name": c["h1"],
         "telephone": SITE["phone"], "email": SITE["email"], "image": f"{BASE}/assets/og.jpg",
         "founder": {"@id": f"{BASE}/#person"}, "areaServed": {"@type": "Place", "name": LAND["cities"][slug]["en"]["name"]},
         "serviceType": [v["en"]["title"] for v in LAND["services"].values()]},
        faq_ld(url, lang, faq),
        {"@type": "Person", "@id": f"{BASE}/#person", "name": SITE["name"]["en"], "alternateName": SITE["name"]["ar"], "url": BASE + "/"},
        crumbs(lang, [(U["home"], page_url(lang)), (L["services"], page_url(lang) + "services/"), (c["name"], url)])]}, ensure_ascii=False, indent=1)
    sfx = " | مايكل عادل" if lang == "ar" else " | Michael Adel"
    desc = c["intro"] if len(c["intro"]) <= 158 else c["intro"][:155].rsplit(" ", 1)[0] + "…"
    return page(lang, main, path, title=c["h1"] + sfx, desc=desc, ld=ld)


def llms():
    """Plain-text summary for AI assistants (llmstxt.org)."""
    U, S = C["ui"]["en"], SITE
    out = [f"# {S['name']['en']} ({S['name']['ar']})", "",
           f"> {C['seo']['en']['description']}", "",
           "## Who he helps"]
    out += [f"- {a['en']['title']}: {a['en']['lead']} " + "; ".join(a["en"]["points"]) for a in C["audiences"]]
    out += ["", "## Services"] + [f"- {s['en']['title']}: {s['en']['body']}" for s in C["services"]]
    out += ["", "## Selected work"]
    for p in C["projects"]:
        link = p["links"].get("web") or p["links"].get("play") or ""
        dl = f" ({p['downloads']} downloads)" if p.get("downloads") else ""
        out.append(f"- {p['en']['name']}{dl}: {p['en']['desc']}" + (f" {link}" if link else ""))
    out += ["", "## Pages", f"- About: {page_url('en')}about/ ({page_url('ar')}about/)"]
    out += [f"- Service — {v['en']['title']}: {page_url('en')}services/{k}/" for k, v in LAND["services"].items()]
    out += [f"- {v['en']['h1']}: {page_url('en')}hire/{k}/" for k, v in LAND["cities"].items()]
    out += [f"- {p['en']['name']}: {page_url('en')}work/{p['slug']}/" for p in C["projects"] if has_page(p)]
    out += ["", "## Articles (Arabic)"] + [f"- {a['title']}: {page_url('ar')}blog/{a['slug']}/ — {a['desc']}" for a in ARTICLES]
    out += ["", "## About", U["about_body"], "",
            "## Areas served", ", ".join(C["areas"]["en"]) + " (works online).", "",
            "## Contact",
            f"- WhatsApp: https://wa.me/{S['whatsapp']}", f"- Phone: {S['phone']}", f"- Email: {S['email']}",
            f"- Website (English): {page_url('en')}", f"- Website (Arabic): {page_url('ar')}"]
    out += [f"- {k}: {v}" for k, v in S["links"].items() if v]
    out += ["", "## FAQ"] + [f"- {q['en'][0]} {q['en'][1]}" for q in C["faq"]]
    return "\n".join(out) + "\n"


def main():
    if DIST.exists():
        shutil.rmtree(DIST)
    shutil.copytree(SRC / "assets", DIST / "assets")
    # root-level files that must stay at the site root (e.g. AdMob's app-ads.txt)
    for f in ("app-ads.txt", "google9cc3e8bc804fec75.html"):
        if (ROOT / f).exists():
            shutil.copy(ROOT / f, DIST / f)
    (DIST / "index.html").write_text(build("en"), encoding="utf-8")
    (DIST / "ar").mkdir()
    (DIST / "ar" / "index.html").write_text(build("ar"), encoding="utf-8")
    (DIST / "404.html").write_text(not_found_page(), encoding="utf-8")

    paths = ["", "about/"] + [f"work/{p['slug']}/" for p in C["projects"] if has_page(p)]
    if LAND["services"]:
        paths += ["services/"] + [f"services/{k}/" for k in LAND["services"]] + [f"hire/{k}/" for k in LAND["cities"]]
    for lang in ("en", "ar"):
        base = DIST if lang == "en" else DIST / "ar"
        (base / "about").mkdir(parents=True)
        (base / "about" / "index.html").write_text(about_page(lang), encoding="utf-8")
        for p in C["projects"]:
            if has_page(p):
                d = base / "work" / p["slug"]; d.mkdir(parents=True)
                (d / "index.html").write_text(project_page(lang, p), encoding="utf-8")

        if LAND["services"]:
            (base / "services").mkdir()
            (base / "services" / "index.html").write_text(services_index(lang), encoding="utf-8")
            for k in LAND["services"]:
                d = base / "services" / k; d.mkdir()
                (d / "index.html").write_text(service_page(lang, k), encoding="utf-8")
            for k in LAND["cities"]:
                d = base / "hire" / k; d.mkdir(parents=True)
                (d / "index.html").write_text(city_page(lang, k), encoding="utf-8")

    if ARTICLES:
        (DIST / "ar" / "blog").mkdir()
        (DIST / "ar" / "blog" / "index.html").write_text(blog_index(), encoding="utf-8")
        for a in ARTICLES:
            d = DIST / "ar" / "blog" / a["slug"]; d.mkdir()
            (d / "index.html").write_text(article_page(a), encoding="utf-8")

    today = date.today().isoformat()
    def alt(x):
        return f'<xhtml:link rel="alternate" hreflang="en" href="{page_url("en")}{x}"/><xhtml:link rel="alternate" hreflang="ar" href="{page_url("ar")}{x}"/>'
    urls = "".join(f'<url><loc>{page_url(l)}{x}</loc><lastmod>{today}</lastmod>{alt(x)}</url>' for x in paths for l in ("en", "ar"))
    urls += "".join(f'<url><loc>{page_url("ar")}{x}</loc><lastmod>{today}</lastmod></url>' for x in ["blog/"] + [f"blog/{a['slug']}/" for a in ARTICLES])
    (DIST / "sitemap.xml").write_text(
        f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">{urls}</urlset>\n',
        encoding="utf-8")
    bots = ["*", "Googlebot", "Bingbot", "GPTBot", "OAI-SearchBot", "ChatGPT-User", "ClaudeBot", "Claude-SearchBot",
            "PerplexityBot", "Google-Extended", "Applebot-Extended", "CCBot"]
    (DIST / "robots.txt").write_text("".join(f"User-agent: {b}\nAllow: /\n\n" for b in bots) + f"Sitemap: {BASE}/sitemap.xml\n", encoding="utf-8")
    (DIST / "llms.txt").write_text(llms(), encoding="utf-8")
    print("Built ->", DIST)


if __name__ == "__main__":
    main()
