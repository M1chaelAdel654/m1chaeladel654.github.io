"""Grab project media: website screenshots, Google Play icons + screenshots.

Run with a Python that has playwright + pillow:
    python tools/fetch_media.py            # all projects
    python tools/fetch_media.py el-hawy    # just one
Writes images to src/assets/img/p/<slug>/ and a manifest to src/media.json
"""
import io
import json
import re
import sys
import urllib.request
from pathlib import Path

from PIL import Image
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent.parent
C = json.loads((ROOT / "src" / "content.json").read_text(encoding="utf-8"))
OUT = ROOT / "src" / "assets" / "img" / "p"
MANIFEST = ROOT / "src" / "media.json"
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/130 Safari/537.36"


def save_webp(data_or_img, path, width=None, quality=80):
    img = data_or_img if isinstance(data_or_img, Image.Image) else Image.open(io.BytesIO(data_or_img))
    img = img.convert("RGBA") if img.mode in ("P", "LA") else img
    if width and img.width > width:
        img = img.resize((width, round(img.height * width / img.width)), Image.LANCZOS)
    path.parent.mkdir(parents=True, exist_ok=True)
    img.save(path, "WEBP", quality=quality, method=6)
    return path.relative_to(ROOT / "src").as_posix()


def download(url):
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=30) as r:
        return r.read()


def play_media(page, url, d):
    page.goto(url + ("&" if "?" in url else "?") + "hl=en", wait_until="domcontentloaded", timeout=60000)
    page.wait_for_timeout(2500)
    res = {}
    og = page.locator('meta[property="og:image"]').first.get_attribute("content")
    if og:
        icon = re.sub(r"=[swh]\d+.*$", "", og) + "=s256"
        res["icon"] = save_webp(download(icon), d / "icon.webp", 256, 90)
    shots = page.eval_on_selector_all(
        'img[alt*="creenshot"]', "els => els.map(e => e.getAttribute('srcset') || e.src)")
    urls = []
    for s in shots:
        u = s.split(" ")[0]
        u = re.sub(r"=[wh]\d+.*$", "", u)
        if u.startswith("http") and u not in urls:
            urls.append(u)
    res["phone"] = [save_webp(download(u + "=w720"), d / f"app-{i}.webp", 540, 78) for i, u in enumerate(urls[:3])]
    return res


def site_media(page, url, d):
    page.goto(url, wait_until="networkidle", timeout=60000)
    page.wait_for_timeout(2500)
    page.evaluate("window.scrollTo(0, 0)")
    res = {}
    res["shot"] = save_webp(page.screenshot(), d / "site.webp", 1280, 78)
    # long screenshot for the hover-scroll effect (cap height)
    # scroll through once so lazy images and on-scroll animations render
    total = page.evaluate("document.documentElement.scrollHeight")
    for y in range(0, min(total, 6000), 400):
        page.evaluate(f"window.scrollTo(0, {y})")
        page.wait_for_timeout(250)
    page.evaluate("window.scrollTo(0, 0)")
    page.wait_for_timeout(1200)
    h = min(page.evaluate("document.documentElement.scrollHeight"), 5200)
    full = Image.open(io.BytesIO(page.screenshot(full_page=True, clip={"x": 0, "y": 0, "width": 1280, "height": h})))
    res["full"] = save_webp(full, d / "site-full.webp", 900, 70)
    # site logo for web-only projects
    icon = page.evaluate("""() => {
      const q = s => document.querySelector(s);
      const el = q('link[rel="apple-touch-icon"]') || q('link[rel="icon"][sizes]') || q('link[rel~="icon"]');
      return el ? el.href : null;
    }""")
    if icon and not icon.endswith(".ico"):
        try:
            res["site_icon"] = save_webp(download(icon), d / "site-icon.webp", 256, 90)
        except Exception as ex:  # noqa: BLE001
            print("   icon failed:", ex)
    return res


def main():
    only = set(sys.argv[1:])
    manifest = json.loads(MANIFEST.read_text(encoding="utf-8")) if MANIFEST.exists() else {}
    with sync_playwright() as pw:
        browser = pw.chromium.launch()
        ctx = browser.new_context(viewport={"width": 1280, "height": 800}, device_scale_factor=1, user_agent=UA, locale="ar-EG")
        page = ctx.new_page()
        for p in C["projects"]:
            slug, links = p["slug"], p["links"]
            if only and slug not in only:
                continue
            if not (links.get("play") or links.get("web")):
                continue
            d = OUT / slug
            m = manifest.get(slug, {})
            print("->", slug)
            if links.get("play"):
                try:
                    m.update(play_media(page, links["play"], d))
                except Exception as ex:  # noqa: BLE001
                    print("   play failed:", ex)
            if links.get("web"):
                try:
                    m.update(site_media(page, links["web"], d))
                except Exception as ex:  # noqa: BLE001
                    print("   site failed:", ex)
            manifest[slug] = m
            print("  ", m)
        browser.close()
    MANIFEST.write_text(json.dumps(manifest, indent=1), encoding="utf-8")


if __name__ == "__main__":
    main()
