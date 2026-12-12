# Michael Adel — Portfolio

Bilingual (Arabic / English) portfolio of Michael Adel, Flutter & mobile app developer.
Static, SEO-first site with a light, client-friendly design aimed at teachers, clinics and business owners.

## Edit content
All text lives in `src/content.json`: projects, audiences (who it's for), process steps, "why me", FAQ and page copy (`ui`).

## Build
```bash
python build.py        # writes the site to dist/  (English at /, Arabic at /ar/)
```
No dependencies — plain Python 3.

## Refresh project screenshots and app icons
Needs `pip install playwright pillow` and `python -m playwright install chromium`.
```bash
python tools/fetch_media.py            # all projects with links
python tools/fetch_media.py el-hawy    # one project
python tools/play_info.py <play-url>   # read an app's name/description/downloads
```

## Deploy
Every push to `main` builds the site and publishes it to GitHub Pages
(`.github/workflows/deploy.yml`).
