#!/usr/bin/env python3
"""Minimalist static site generator for Fadimarayati.github.io."""

from __future__ import annotations

import html
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / "data"


def esc(value: str) -> str:
    return html.escape(value, quote=True)


def head_html(title: str, favicon: str) -> str:
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{esc(title)}</title>
  <link rel="icon" type="image/svg+xml" href="{esc(favicon)}">
  <link rel="stylesheet" href="styles.css">
</head>"""


def render_socials(socials: list[dict[str, str]]) -> str:
    return "\n      ".join(
        f'<a href="{esc(item["url"])}" target="_blank" rel="noopener">{esc(item["label"])}</a>'
        for item in socials
    )


def split_into_columns(items: list[dict], num_cols: int = 3) -> list[tuple[int, list[dict]]]:
    total = len(items)
    if total == 0:
        return []
    base, extra = divmod(total, num_cols)
    columns: list[tuple[int, list[dict]]] = []
    idx = 0
    for col in range(num_cols):
        size = base + (1 if col < extra else 0)
        if size > 0:
            columns.append((idx + 1, items[idx : idx + size]))
            idx += size
    return columns


def render_book_item(book: dict) -> str:
    title = book.get("title", "").strip()
    author = book.get("author", "").strip()
    label = f"{title} - {author}" if author else title
    url = (book.get("url") or "").strip()
    quote = (book.get("quote") or "").strip()

    if url:
        inner = f'<a href="{esc(url)}" target="_blank" rel="noopener">{esc(label)}</a>'
    else:
        inner = esc(label)

    lines = [
        "          <li>",
        f'            <span class="book-title">{inner}</span>',
    ]
    if quote:
        lines.append(f'            <p class="book-quote">“{esc(quote)}”</p>')
    lines.append("          </li>")
    return "\n".join(lines)


def render_paper_item(paper: dict) -> str:
    title = paper.get("title", "").strip()
    authors = paper.get("authors", "").strip()
    journal = paper.get("journal", "").strip()
    url = (paper.get("url") or "").strip()
    takeaway = (paper.get("takeaway") or "").strip()
    contribution = (paper.get("contribution") or "").strip()

    if url:
        inner = f'<a href="{esc(url)}" target="_blank" rel="noopener">{esc(title)}</a>'
    else:
        inner = esc(title)

    own_tag = f' <span class="paper-own">[{esc(contribution)}]</span>' if contribution else ""
    meta = " — ".join(part for part in (authors, journal) if part)

    lines = [
        "          <li>",
        f'            <span class="book-title">{inner}</span>{own_tag}',
    ]
    if meta:
        lines.append(f'            <p class="paper-meta">{esc(meta)}</p>')
    if takeaway:
        lines.append(f'            <p class="book-quote">{esc(takeaway)}</p>')
    lines.append("          </li>")
    return "\n".join(lines)


def render_index(profile: dict, book_years: list[str], paper_years: list[str]) -> str:
    name = profile["name"]
    headshot = profile["headshot"]
    favicon = profile["favicon"]
    socials_html = render_socials(profile.get("socials", []))

    photo_block = ""
    if profile.get("show_photography"):
        photo_block = '    <p class="featured-nav"><a href="photography.html">Photography</a></p>\n'

    book_nav = "\n".join(
        f'          <li><a href="books{esc(y)}.html">Books I Read In {esc(y)}</a></li>'
        for y in book_years
    )
    paper_nav = "\n".join(
        f'          <li><a href="papers{esc(y)}.html">Papers I Read In {esc(y)}</a></li>'
        for y in paper_years
    )

    return f"""{head_html(name, favicon)}
<body>
  <main class="home-container">
    <h1>{esc(name)}</h1>
    <img class="headshot" src="{esc(headshot)}" alt="{esc(name)}">
    <nav class="social-links" aria-label="Social links">
      {socials_html}
    </nav>
{photo_block}    <div class="home-sections">
      <section class="home-section" aria-label="Books by year">
        <h2>Books</h2>
        <ul class="nav-links">
{book_nav}
        </ul>
      </section>
      <section class="home-section" aria-label="Research papers by year">
        <h2>Research Papers</h2>
        <ul class="nav-links">
{paper_nav}
        </ul>
      </section>
    </div>
  </main>
</body>
</html>
"""


def render_year_page(
    profile: dict,
    year: str,
    items: list[dict],
    years: list[str],
    *,
    kind: str,
) -> str:
    name = profile["name"]
    headshot = profile["headshot"]
    favicon = profile["favicon"]
    socials_html = render_socials(profile.get("socials", []))

    is_papers = kind == "papers"
    prefix = "papers" if is_papers else "books"
    page_title = f"{year} Research Papers" if is_papers else f"{year} Reading List"
    heading = f"A Year In Papers ({year})" if is_papers else f"A Year In Books ({year})"
    aria_label = f"Research papers from {year}" if is_papers else f"Books read in {year}"
    item_renderer = render_paper_item if is_papers else render_book_item

    idx = years.index(year)
    older_year = years[idx + 1] if idx + 1 < len(years) else None
    newer_year = years[idx - 1] if idx > 0 else None

    subnav_parts = []
    if older_year:
        subnav_parts.append(f'You can read last year\'s <a href="{prefix}{esc(older_year)}.html">here</a>.')
    elif newer_year:
        subnav_parts.append(f'You can read next year\'s <a href="{prefix}{esc(newer_year)}.html">here</a>.')
    subnav_html = f'      <p class="year-subnav">{" ".join(subnav_parts)}</p>' if subnav_parts else ""

    columns = split_into_columns(items, num_cols=3)
    col_blocks = []
    for start_num, col_items in columns:
        items_html = "\n".join(item_renderer(item) for item in col_items)
        col_blocks.append(
            f"""      <div class="books-col">
        <ol start="{start_num}">
{items_html}
        </ol>
      </div>"""
        )

    return f"""{head_html(page_title, favicon)}
<body>
  <main class="year-page">
    <header class="year-header">
      <nav class="top-nav" aria-label="Navigation">
        <img class="headshot-sm" src="{esc(headshot)}" alt="{esc(name)}">
        <a class="home-link" href="index.html">Home</a>
        {socials_html}
      </nav>
      <h1>{esc(heading)}</h1>
{subnav_html}
    </header>

    <section class="books-grid" aria-label="{esc(aria_label)}">
{chr(10).join(col_blocks)}
    </section>
  </main>
</body>
</html>
"""


def main() -> None:
    profile = json.loads((DATA_DIR / "profile.json").read_text(encoding="utf-8"))
    books_by_year = json.loads((DATA_DIR / "books.json").read_text(encoding="utf-8"))
    papers_path = DATA_DIR / "papers.json"
    papers_by_year = json.loads(papers_path.read_text(encoding="utf-8")) if papers_path.exists() else {}

    book_years = sorted(books_by_year.keys(), key=int, reverse=True)
    paper_years = sorted(papers_by_year.keys(), key=int, reverse=True)

    # Remove stale generated year pages
    valid_book_pages = {f"books{y}.html" for y in book_years}
    for old_page in ROOT.glob("books*.html"):
        if old_page.name not in valid_book_pages:
            old_page.unlink()

    valid_paper_pages = {f"papers{y}.html" for y in paper_years}
    for old_page in ROOT.glob("papers*.html"):
        if old_page.name not in valid_paper_pages:
            old_page.unlink()

    (ROOT / "index.html").write_text(render_index(profile, book_years, paper_years), encoding="utf-8")

    for year in book_years:
        (ROOT / f"books{year}.html").write_text(
            render_year_page(profile, year, books_by_year[year], book_years, kind="books"),
            encoding="utf-8",
        )

    for year in paper_years:
        (ROOT / f"papers{year}.html").write_text(
            render_year_page(profile, year, papers_by_year[year], paper_years, kind="papers"),
            encoding="utf-8",
        )

    (ROOT / ".nojekyll").write_text("", encoding="utf-8")
    total_books = sum(len(books_by_year[y]) for y in book_years)
    total_papers = sum(len(papers_by_year[y]) for y in paper_years)
    print(
        f"Built index.html, {len(book_years)} book pages ({total_books} books), "
        f"and {len(paper_years)} paper pages ({total_papers} papers)."
    )


if __name__ == "__main__":
    main()
