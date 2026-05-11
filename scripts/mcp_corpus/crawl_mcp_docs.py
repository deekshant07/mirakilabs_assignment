#!/usr/bin/env python3
"""
Crawl https://modelcontextprotocol.io and write one markdown file per URL.

Two engines:
  - requests (default): parse sitemap.xml, fetch HTML, extract #content-area,
    convert with markdownify. No API key.
  - firecrawl: uses Firecrawl crawl API (sitemap-only, main content, markdown).
    Set FIRECRAWL_API_KEY. Install: pip install firecrawl-py

Typical pipeline:
  1) python scripts/mcp_corpus/crawl_mcp_docs.py --output-dir data/mcp_docs_raw
  2) python scripts/mcp_corpus/clean_mcp_docs.py --input-dir data/mcp_docs_raw \\
        --output-dir data/mcp_docs_crawled

Dependencies: pip install requests beautifulsoup4 markdownify
"""

from __future__ import annotations

import argparse
import os
import sys
import time
import xml.etree.ElementTree as ET
from pathlib import Path
from urllib.parse import urlparse
from urllib.request import Request, urlopen

_SCRIPT_DIR = Path(__file__).resolve().parent
if str(_SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(_SCRIPT_DIR))

from mcp_corpus_utils import url_to_docs_filename

SITEMAP_URL = "https://modelcontextprotocol.io/sitemap.xml"
SM = "{http://www.sitemaps.org/schemas/sitemap/0.9}"
USER_AGENT = "Mozilla/5.0 (compatible; mcp-corpus-scraper/1.0; +https://modelcontextprotocol.io)"


def load_sitemap_urls(session) -> list[str]:
    r = session.get(SITEMAP_URL, timeout=30)
    r.raise_for_status()
    root = ET.fromstring(r.content)
    urls: list[str] = []
    for loc in root.findall(f".//{SM}loc"):
        if loc.text:
            urls.append(loc.text.strip())
    # De-dupe while preserving order
    seen: set[str] = set()
    out: list[str] = []
    for u in urls:
        host = urlparse(u).netloc
        if host not in ("modelcontextprotocol.io", "www.modelcontextprotocol.io"):
            continue
        if u not in seen:
            seen.add(u)
            out.append(u)
    return out


def extract_content_area_html(html: str) -> str | None:
    from bs4 import BeautifulSoup

    soup = BeautifulSoup(html, "html.parser")
    root = soup.select_one("#content-area")
    if not root:
        root = soup.find("article")
    if not root:
        return None

    for selector in (
        "#table-of-contents",
        "#table-of-contents-layout",
        "nav",
        "footer",
        "aside",
        "button",
    ):
        for tag in root.select(selector):
            tag.decompose()

    return str(root)


def crawl_requests(
    output_dir: Path,
    urls: list[str],
    *,
    sleep_s: float,
    min_words: int,
    limit: int | None,
) -> None:
    import requests
    from markdownify import markdownify as md

    session = requests.Session()
    session.headers.update({"User-Agent": USER_AGENT})

    if limit is not None:
        urls = urls[:limit]

    output_dir.mkdir(parents=True, exist_ok=True)

    for i, url in enumerate(urls):
        print(f"[{i + 1}/{len(urls)}] {url}")
        try:
            res = session.get(url, timeout=30)
            res.raise_for_status()
        except Exception as e:
            print(f"  skip (fetch): {e}")
            continue

        fragment = extract_content_area_html(res.text)
        if not fragment:
            print("  skip (no #content-area / article)")
            continue

        markdown = md(fragment, heading_style="ATX")
        nwords = len(markdown.split())
        if nwords < min_words:
            print(f"  skip (too short: {nwords} words)")
            continue

        out_path = output_dir / url_to_docs_filename(url)
        out_path.write_text(markdown, encoding="utf-8")
        time.sleep(sleep_s)


def crawl_firecrawl(
    output_dir: Path,
    start_url: str,
    *,
    limit: int,
    min_words: int,
) -> None:
    try:
        from firecrawl import Firecrawl
    except ImportError as e:
        raise SystemExit("Install firecrawl-py: pip install firecrawl-py") from e

    api_key = os.environ.get("FIRECRAWL_API_KEY")
    if not api_key:
        raise SystemExit("Set FIRECRAWL_API_KEY for --engine firecrawl")

    client = Firecrawl(api_key=api_key)
    job = client.crawl(
        url=start_url,
        limit=limit,
        sitemap="only",
        scrape_options={"formats": ["markdown"], "only_main_content": True},
        poll_interval=2,
        timeout=900,
    )

    output_dir.mkdir(parents=True, exist_ok=True)
    data = getattr(job, "data", None) or []
    if not data:
        print("Firecrawl returned no documents; check job status / limits.")
        return

    for doc in data:
        md_text = getattr(doc, "markdown", None)
        meta = getattr(doc, "metadata", None)
        url = None
        if meta is not None:
            url = getattr(meta, "source_url", None) or getattr(meta, "sourceURL", None)
        if not md_text and isinstance(doc, dict):
            md_text = doc.get("markdown")
            m = doc.get("metadata") or {}
            url = m.get("sourceURL") or m.get("source_url")
        if not url or not md_text:
            continue
        nwords = len(md_text.split())
        if nwords < min_words:
            continue
        out_path = output_dir / url_to_docs_filename(url)
        out_path.write_text(md_text, encoding="utf-8")
        print("wrote", out_path.name)


def main() -> None:
    parser = argparse.ArgumentParser(description="Crawl MCP official docs to markdown files.")
    parser.add_argument(
        "--engine",
        choices=("requests", "firecrawl"),
        default="requests",
        help="requests: free sitemap+HTML scrape; firecrawl: API crawl (needs key)",
    )
    parser.add_argument(
        "--output-dir",
        type=Path,
        default=Path("data/mcp_docs_raw"),
        help="Directory for uncleaned markdown files",
    )
    parser.add_argument("--limit", type=int, default=None, help="Max pages (requests: cap URLs; firecrawl: crawl limit)")
    parser.add_argument("--min-words", type=int, default=80, help="Skip pages with fewer words")
    parser.add_argument("--sleep", type=float, default=0.25, help="Delay between requests (requests engine only)")
    parser.add_argument(
        "--firecrawl-start-url",
        default="https://modelcontextprotocol.io/",
        help="Start URL when using --engine firecrawl",
    )
    args = parser.parse_args()

    if args.engine == "requests":
        import requests

        session = requests.Session()
        session.headers.update({"User-Agent": USER_AGENT})
        urls = load_sitemap_urls(session)
        print(f"Sitemap URLs (modelcontextprotocol.io): {len(urls)}")
        crawl_requests(
            args.output_dir,
            urls,
            sleep_s=args.sleep,
            min_words=args.min_words,
            limit=args.limit,
        )
    else:
        lim = args.limit if args.limit is not None else 120
        crawl_firecrawl(
            args.output_dir,
            args.firecrawl_start_url,
            limit=lim,
            min_words=args.min_words,
        )

    print("Done.")


if __name__ == "__main__":
    main()
