#!/usr/bin/env python3
"""
Post-process crawled MCP markdown: remove header chrome, search UI, on-page TOC, etc.

  python scripts/mcp_corpus/clean_mcp_docs.py \\
      --input-dir data/mcp_docs_raw --output-dir data/mcp_docs_crawled

Input and output directories may be the same (overwrite after backup).
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

_SCRIPT_DIR = Path(__file__).resolve().parent
if str(_SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(_SCRIPT_DIR))

from mcp_corpus_utils import clean_mcp_markdown


def main() -> None:
    p = argparse.ArgumentParser(description="Clean MCP docs markdown files in bulk.")
    p.add_argument("--input-dir", type=Path, required=True)
    p.add_argument("--output-dir", type=Path, required=True)
    p.add_argument(
        "--min-words-after",
        type=int,
        default=0,
        help="If >0, drop files whose cleaned body still has fewer words",
    )
    args = p.parse_args()

    args.output_dir.mkdir(parents=True, exist_ok=True)
    paths = sorted(args.input_dir.glob("*.md"))
    kept = 0
    for src in paths:
        text = src.read_text(encoding="utf-8")
        cleaned = clean_mcp_markdown(text)
        if args.min_words_after > 0 and len(cleaned.split()) < args.min_words_after:
            print("drop (short after clean):", src.name)
            continue
        (args.output_dir / src.name).write_text(cleaned, encoding="utf-8")
        kept += 1
    print(f"Wrote {kept} file(s) to {args.output_dir}")


if __name__ == "__main__":
    main()
