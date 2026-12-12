# Michael Adel — Portfolio

Bilingual (Arabic / English) portfolio of Michael Adel, Flutter & mobile app developer.
Static, SEO-first site with a "Widget Tree" design.

## Edit content
All text, projects and services live in `src/content.json`.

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
