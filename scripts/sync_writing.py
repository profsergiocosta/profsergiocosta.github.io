#!/usr/bin/env python3
"""Render recent personal notes from LambdaGeo's public Jekyll posts.

No post body is copied; only the title, date and canonical permalink.
Posts without an explicit matching author are intentionally omitted.
"""
import argparse
import datetime as dt
import html
import re
import unicodedata
from pathlib import Path

import yaml

BLOG = "https://lambdageo.github.io"
ARCHIVE = "https://lambdageo.github.io/blog/"
AUTHORS = {"sergio souza costa", "sergio costa", "profsergiocosta"}
INSTITUTIONAL = {
    "edital", "editais", "selecao", "selection", "call for applications",
    "chamada publica", "comunicado", "announcement", "institutional",
    "institucional", "processo seletivo", "inscricoes",
}
MONTHS = ("January February March April May June July August September October November December").split()

def norm(value):
    return "".join(c for c in unicodedata.normalize("NFKD", str(value).casefold())
                   if not unicodedata.combining(c)).strip()

def words(value):
    if isinstance(value, list):
        return {norm(x) for x in value}
    return set(norm(value or "").split())

def posts_from(source, today=None):
    today = today or dt.date.today()
    posts = []
    files = sorted(p for p in source.rglob("*") if p.is_file() and p.suffix.lower() in {".md", ".markdown", ".html"})
    if not files:
        raise ValueError(f"No source posts found in {source}; refusing to erase the current section.")
    for file in files:
        raw = file.read_text(encoding="utf-8-sig")
        front = re.match(r"^---\s*\n(.*?)\n---\s*(?:\n|$)", raw, re.S)
        if not front:
            continue
        meta = yaml.safe_load(front.group(1))
        if not isinstance(meta, dict):
            raise ValueError(f"Invalid front matter: {file}")
        authors = meta.get("author", meta.get("authors", []))
        if not isinstance(authors, list):
            authors = [authors]
        if not any(norm(a.get("name", "") if isinstance(a, dict) else a) in AUTHORS for a in authors):
            continue
        if meta.get("published") is False or meta.get("personal_page") is False:
            continue
        title = str(meta.get("title") or "").strip()
        if not title:
            continue
        title_norm = norm(title)
        keywords = words(meta.get("tags")) | words(meta.get("categories"))
        if keywords & INSTITUTIONAL or any(re.search(r"\b" + re.escape(term) + r"\b", title_norm) for term in INSTITUTIONAL):
            continue
        # Jekyll posts are dated by their front matter or filename.
        date_text = str(meta.get("date") or file.name[:10])[:10]
        date = dt.date.fromisoformat(date_text)
        if date > today:
            continue
        slug = re.sub(r"^\d{4}-\d{2}-\d{2}-", "", file.stem)
        permalink = str(meta.get("permalink") or f"/blog/{date.year}/{slug}/")
        if not re.fullmatch(r"/blog/[A-Za-z0-9/_-]+/?", permalink):
            raise ValueError(f"Unexpected blog permalink: {permalink!r} in {file}")
        posts.append((date, title, BLOG + permalink))
    return sorted(posts, reverse=True)[:2]

def replace_block(page, name, block):
    begin = f"<!-- BEGIN AUTO {name} -->"
    end = f"<!-- END AUTO {name} -->"
    if page.count(begin) != 1 or page.count(end) != 1 or page.index(begin) > page.index(end):
        raise ValueError(f"Missing or duplicate markers for {name}")
    start = page.index(begin) + len(begin)
    finish = page.index(end)
    return page[:start] + block + page[finish:]

def section(posts):
    if not posts:
        return "\n"
    rows = []
    for date, title, url in posts:
        displayed = f"{date.day} {MONTHS[date.month-1]} {date.year}"
        rows.append(
            f'<article class="notes"><time datetime="{date.isoformat()}">{displayed}</time>'
            f'<h3><a href="{html.escape(url, quote=True)}">{html.escape(title)}</a></h3></article>'
        )
    return ('\n<section id="writing" class="section-grid" aria-labelledby="writing-title">'
            '<div><h2 id="writing-title">Notes &amp; reflections</h2></div>\n<div class="writing-list">\n'
            + "\n".join(rows)
            + f'\n<a class="text-link" href="{ARCHIVE}">More articles →</a>\n</div></section>\n')

def sync(source, site):
    posts = posts_from(source)
    updates = {}
    for name, href in (("index.html", "#writing"), ("sketchbook.html", "index.html#writing")):
        page = site / name
        content = page.read_text(encoding="utf-8")
        content = replace_block(content, "WRITING NAV", f'<a href="{href}">Writing</a>' if posts else "")
        if name == "index.html":
            content = replace_block(content, "WRITING", section(posts))
        updates[page] = content
    for page, content in updates.items():
        page.write_text(content, encoding="utf-8")
    print(f"Selected {len(posts)} post(s).")

if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--posts", type=Path, required=True)
    p.add_argument("--site", type=Path, default=Path("."))
    args = p.parse_args()
    sync(args.posts, args.site)
