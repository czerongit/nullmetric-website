#!/usr/bin/env python3
"""Build only approved public website files. No network or internal repo access."""
from __future__ import annotations

import argparse
import datetime as dt
import html
import re
import shutil
from pathlib import Path
from markdown_it import MarkdownIt

ROOT = Path(__file__).resolve().parent
STATIC = ROOT / "static"
CONTENT = ROOT / "opinions"
DIST = ROOT / "dist"
PREVIEW = ROOT / "preview-dist"
DEMO_CONTENT = ROOT / "demo-opinions"
MARKER = ".nullmetric-generated"
FILENAME = re.compile(r"^(\d{4}-\d{2}-\d{2})-([a-z0-9]+(?:-[a-z0-9]+)*)\.md$")
MD = MarkdownIt("commonmark", {"html": False}).enable("table")
ASSETS = ("event-horizon.png", "null-metric-mark.png", "site.css", "theme.js")

def esc(value: str) -> str:
    return html.escape(value, quote=True)

def readable(date: dt.date) -> str:
    return f"{date.strftime('%B')} {date.day}, {date.year}"

def read_opinions(content: Path) -> list[dict]:
    posts = []
    for path in sorted(content.glob("*.md")):
        if path.is_symlink():
            raise ValueError(f"Symlink not allowed in public opinions: {path.name}")
        match = FILENAME.fullmatch(path.name)
        if not match:
            raise ValueError(f"Expected YYYY-MM-DD-slug.md: {path.name}")
        date = dt.date.fromisoformat(match[1])
        source = path.read_text(encoding="utf-8").strip()
        title_line, _, body = source.partition("\n")
        if not title_line.startswith("# ") or not title_line[2:].strip():
            raise ValueError(f"First line must be '# Title': {path.name}")
        if not body.strip():
            raise ValueError(f"Empty opinion: {path.name}")
        title = title_line[2:].strip()
        posts.append({"title": title, "date": date, "slug": path.stem, "body": MD.render(body.strip())})
    return sorted(posts, key=lambda post: (post["date"], post["slug"]), reverse=True)

def page(*, title: str, content: str, prefix: str) -> str:
    return f'''<!doctype html>
<html lang="en" data-editorial-theme="dark">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <meta name="theme-color" content="#141414">
  <title>{esc(title)} · Null Metric</title>
  <script src="{prefix}assets/theme.js"></script>
  <link rel="stylesheet" href="{prefix}assets/site.css">
</head>
<body class="editorial">
  <header class="site-header editorial-header">
    <a class="header-wordmark" href="{prefix}" aria-label="Null Metric home">Null Metric</a>
    <nav class="editorial-nav" aria-label="Main navigation">
      <button class="theme-toggle" id="theme-toggle" type="button" aria-label="Dark theme" aria-pressed="true" hidden>
        <svg class="theme-moon" viewBox="0 0 20 20" width="17" height="17" fill="none" aria-hidden="true"><path d="M17.5 13.3A8 8 0 0 1 6.7 2.5a8 8 0 1 0 10.8 10.8Z" stroke="currentColor" stroke-width="1.35" stroke-linejoin="round"/></svg>
        <svg class="theme-sun" viewBox="0 0 20 20" width="17" height="17" fill="none" aria-hidden="true"><circle cx="10" cy="10" r="3.5" stroke="currentColor" stroke-width="1.3"/><path d="M10 1v2m0 14v2M1 10h2m14 0h2M3.64 3.64l1.42 1.42m9.88 9.88 1.42 1.42m0-12.72-1.42 1.42m-9.88 9.88-1.42 1.42" stroke="currentColor" stroke-width="1.3" stroke-linecap="round"/></svg>
        <span id="theme-label">Light</span>
      </button>
      <a class="nav-link" href="{prefix}">Home</a>
    </nav>
  </header>
{content}
</body>
</html>
'''

def archive(posts: list[dict], preview: bool = False) -> str:
    if posts:
        rows = "\n".join(
            f'<li><a class="archive-entry" href="{post["slug"]}/">'
            f'<time datetime="{post["date"].isoformat()}">{readable(post["date"])}</time>'
            f'<span class="entry-title">{esc(post["title"])}</span><span class="entry-arrow" aria-hidden="true">→</span></a></li>'
            for post in posts
        )
        listing = f'<ul class="archive">{rows}</ul>'
    else:
        listing = '<div class="archive"><p class="archive-empty">No opinions published yet.</p></div>'
    preview_note = '<p class="preview-note">Preview examples · not published</p>' if preview else ""
    return page(title="Opinions", prefix="../", content=f'''  <main class="opinions-main">
    <h1 class="opinions-title">Opinions</h1>
    {preview_note}
    {listing}
  </main>''')

def article(post: dict, preview: bool = False) -> str:
    preview_note = '<p class="preview-note">Preview example · not published</p>' if preview else ""
    return page(title=post["title"], prefix="../../", content=f'''  <main class="article-main">
    <a class="back-link" href="../">← All opinions</a>
    <article>
      {preview_note}
      <h1 class="post-title">{esc(post["title"])}</h1>
      <time class="post-date" datetime="{post["date"].isoformat()}">{readable(post["date"])}</time>
      <div class="prose">{post["body"]}</div>
    </article>
  </main>''')

def build(output: Path = DIST, content: Path = CONTENT, *, preview: bool = False) -> None:
    # Validate everything before touching a previously generated output.
    if preview and output.resolve() == DIST.resolve():
        raise ValueError("Preview examples must not be written to public dist")
    if content.resolve() == DEMO_CONTENT.resolve() and not preview:
        raise ValueError("Demo content requires preview mode")
    posts = read_opinions(content)
    if output.is_symlink():
        raise ValueError("Refusing symlink output directory")
    if output.exists():
        if not (output / MARKER).is_file():
            raise ValueError(f"Refusing to replace non-generated directory: {output}")
        shutil.rmtree(output)
    output.mkdir(parents=True)
    (output / MARKER).write_text("Generated output. Do not edit.\n", encoding="utf-8")
    (output / ".nojekyll").touch()
    (output / "assets").mkdir()
    for name in ASSETS:
        shutil.copyfile(STATIC / "assets" / name, output / "assets" / name)
    shutil.copyfile(STATIC / "index.html", output / "index.html")
    # Match the GitHub Pages custom-domain setting in production builds.
    if not preview and (STATIC / "CNAME").is_file():
        shutil.copyfile(STATIC / "CNAME", output / "CNAME")
    (output / "opinions").mkdir()
    (output / "opinions" / "index.html").write_text(archive(posts, preview), encoding="utf-8")
    for post in posts:
        folder = output / "opinions" / post["slug"]
        folder.mkdir()
        (folder / "index.html").write_text(article(post, preview), encoding="utf-8")
    print(f"Built {len(posts)} opinion(s) to {output}")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path)
    parser.add_argument("--preview", action="store_true", help="Build clearly labelled local-only example posts")
    args = parser.parse_args()
    build(args.output or (PREVIEW if args.preview else DIST), DEMO_CONTENT if args.preview else CONTENT, preview=args.preview)
