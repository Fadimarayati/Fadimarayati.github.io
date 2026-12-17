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


def render_index(profile: dict, years: list[str]) -> str:
    name = profile["name"]
    headshot = profile["headshot"]
    favicon = profile["favicon"]
    socials_html = render_socials(profile.get("socials", []))

    nav_items = []
    if profile.get("show_photography"):
        nav_items.append('      <li class="section-gap"><a href="photography.html">Photography</a></li>')
    for year in years:
        nav_items.append(f'      <li><a href="books{esc(year)}.html">Books I Read In {esc(year)}</a></li>')
    nav_html = "\n".join(nav_items)

    return f"""{head_html(name, favicon)}
<body>
  <main class="home-container">
    <h1>{esc(name)}</h1>
    <img class="headshot" src="{esc(headshot)}" alt="{esc(name)}">
    <nav class="social-links" aria-label="Social links">
      {socials_html}
    </nav>
    <ul class="nav-links" aria-label="Reading lists by year">
{nav_html}
    </ul>
  </main>
</body>
</html>
"""


def render_year_page(profile: dict, year: str, books: list[dict], years: list[str]) -> str:
    name = profile["name"]
    headshot = profile["headshot"]
    favicon = profile["favicon"]
    socials_html = render_socials(profile.get("socials", []))

    idx = years.index(year)
    older_year = years[idx + 1] if idx + 1 < len(years) else None
    newer_year = years[idx - 1] if idx > 0 else None

    subnav_parts = []
    if older_year:
        subnav_parts.append(f'You can read last year\'s <a href="books{esc(older_year)}.html">here</a>.')
    elif newer_year:
        subnav_parts.append(f'You can read next year\'s <a href="books{esc(newer_year)}.html">here</a>.')
    subnav_html = f'      <p class="year-subnav">{" ".join(subnav_parts)}</p>' if subnav_parts else ""

    columns = split_into_columns(books, num_cols=3)
    col_blocks = []
    for start_num, col_books in columns:
        items_html = "\n".join(render_book_item(book) for book in col_books)
        col_blocks.append(
            f"""      <div class="books-col">
        <ol start="{start_num}">
{items_html}
        </ol>
      </div>"""
        )

    return f"""{head_html(f"{year} Reading List", favicon)}
<body>
  <main class="year-page">
    <header class="year-header">
      <nav class="top-nav" aria-label="Navigation">
        <img class="headshot-sm" src="{esc(headshot)}" alt="{esc(name)}">
        <a class="home-link" href="index.html">Home</a>
        {socials_html}
      </nav>
      <h1>A Year In Books ({esc(year)})</h1>
{subnav_html}
    </header>

    <section class="books-grid" aria-label="Books read in {esc(year)}">
{chr(10).join(col_blocks)}
    </section>
  </main>
</body>
</html>
"""


def main() -> None:
    profile = json.loads((DATA_DIR / "profile.json").read_text(encoding="utf-8"))
    books_by_year = json.loads((DATA_DIR / "books.json").read_text(encoding="utf-8"))
    years = sorted(books_by_year.keys(), key=int, reverse=True)

    # Remove any stale books*.html pages not in current years
    valid_pages = {f"books{y}.html" for y in years}
    for old_page in ROOT.glob("books*.html"):
        if old_page.name not in valid_pages:
            old_page.unlink()

    (ROOT / "index.html").write_text(render_index(profile, years), encoding="utf-8")
    for year in years:
        (ROOT / f"books{year}.html").write_text(
            render_year_page(profile, year, books_by_year[year], years),
            encoding="utf-8",
        )

    (ROOT / ".nojekyll").write_text("", encoding="utf-8")
    total = sum(len(books_by_year[y]) for y in years)
    print(f"Built index.html and {len(years)} year pages ({years[-1]}–{years[0]}, {total} books total).")


if __name__ == "__main__":
    main()
