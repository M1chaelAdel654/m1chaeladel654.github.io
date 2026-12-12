"""Print name, developer, downloads and description of Google Play apps.

    python tools/play_info.py <play-url> [<play-url> ...]
"""
import sys

from playwright.sync_api import sync_playwright

with sync_playwright() as pw:
    b = pw.chromium.launch()
    page = b.new_page(locale="en-US")
    for url in sys.argv[1:]:
        page.goto(url, wait_until="domcontentloaded", timeout=60000)
        page.wait_for_timeout(2500)
        info = page.evaluate("""() => {
          const t = s => (document.querySelector(s) || {}).innerText || '';
          const body = document.body.innerText;
          const dl = (body.match(/([\\d.,]+[KM]?\\+)\\s*\\n?\\s*Downloads/) || [])[1] || '';
          const upd = (body.match(/Updated on\\s*\\n?\\s*([A-Za-z]+ \\d+, \\d{4})/) || [])[1] || '';
          return { name: t('h1'), dev: t('a[href*="/store/apps/dev"] span') || t('a[href*="/store/apps/developer"] span'),
                   downloads: dl, updated: upd,
                   about: t('[data-g-id="description"]') || (document.querySelector('meta[name="description"]') || {}).content };
        }""")
        print("=" * 60)
        print(url)
        for k, v in info.items():
            print(f"{k}: {v}")
    b.close()
