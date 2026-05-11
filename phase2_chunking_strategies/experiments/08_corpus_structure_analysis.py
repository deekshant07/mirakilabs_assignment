"""
Corpus Structure Analysis
==========================

Analyzes natural section lengths in the MCP corpus to explain why
optimal chunk size is corpus-dependent.

Key question: Do natural section boundaries in MCP docs align with
naive_large (800w) rather than naive_medium (400w)?

Usage:
    python phase2_chunking_strategies/experiments/08_corpus_structure_analysis.py
"""

import re
from pathlib import Path
from collections import Counter

SCRIPT_DIR = Path(__file__).resolve().parent
PROJECT_ROOT = SCRIPT_DIR.parent.parent
DOCS_DIR = PROJECT_ROOT / "data" / "mcp_docs_crawled"
SDK_DIR = PROJECT_ROOT / "data" / "mcp_python_sdk_filtered"

CHUNK_SIZES = {
    "naive_small":  200,
    "naive_medium": 400,
    "naive_large":  800,
}


def word_count(text: str) -> int:
    return len(text.split())


def extract_markdown_sections(text: str) -> list[str]:
    """Split markdown by any header level (##, ###, etc.)."""
    sections = re.split(r'\n#{1,6}\s+', text)
    return [s.strip() for s in sections if s.strip()]


def extract_code_units(text: str) -> list[str]:
    """Extract top-level functions and classes from Python/text files."""
    units = re.split(r'\n(?=def |class )', text)
    return [u.strip() for u in units if u.strip()]


def analyze_corpus():
    all_section_lengths = []
    doc_section_lengths = []
    code_unit_lengths = []

    doc_files = list(DOCS_DIR.glob("*.md")) + list(DOCS_DIR.glob("*.txt"))
    sdk_files = list(SDK_DIR.glob("*.md")) + list(SDK_DIR.glob("*.txt"))

    print("=" * 60)
    print("CORPUS STRUCTURE ANALYSIS")
    print("=" * 60)
    print(f"Docs files : {len(doc_files)}")
    print(f"SDK files  : {len(sdk_files)}")

    for filepath in doc_files:
        text = filepath.read_text(errors="ignore")
        sections = extract_markdown_sections(text)
        lengths = [word_count(s) for s in sections if word_count(s) > 20]
        doc_section_lengths.extend(lengths)
        all_section_lengths.extend(lengths)

    for filepath in sdk_files:
        text = filepath.read_text(errors="ignore")
        if filepath.suffix in (".py", ".txt"):
            units = extract_code_units(text)
            lengths = [word_count(u) for u in units if word_count(u) > 10]
            code_unit_lengths.extend(lengths)
            all_section_lengths.extend(lengths)
        else:
            sections = extract_markdown_sections(text)
            lengths = [word_count(s) for s in sections if word_count(s) > 20]
            all_section_lengths.extend(lengths)

    def stats(lengths: list[int], label: str):
        if not lengths:
            return
        lengths_sorted = sorted(lengths)
        n = len(lengths_sorted)
        median = lengths_sorted[n // 2]
        mean = sum(lengths_sorted) // n
        p25 = lengths_sorted[n // 4]
        p75 = lengths_sorted[(3 * n) // 4]
        p90 = lengths_sorted[int(0.9 * n)]

        print(f"\n{label} ({n} units)")
        print(f"  Median : {median:>5} words")
        print(f"  Mean   : {mean:>5} words")
        print(f"  P25    : {p25:>5} words")
        print(f"  P75    : {p75:>5} words")
        print(f"  P90    : {p90:>5} words")

        print(f"\n  Distribution vs chunk sizes:")
        buckets = [
            ("< 200w  (fits naive_small)",   lambda x: x < 200),
            ("200-400w (fits naive_medium)", lambda x: 200 <= x < 400),
            ("400-800w (fits naive_large)",  lambda x: 400 <= x < 800),
            ("> 800w  (exceeds all)",         lambda x: x >= 800),
        ]
        for label_b, fn in buckets:
            count = sum(1 for x in lengths_sorted if fn(x))
            pct = count * 100 // n
            bar = "#" * (pct // 2)
            print(f"  {label_b:35} {pct:>3}%  {bar}")

    stats(all_section_lengths, "ALL UNITS (docs + code)")
    stats(doc_section_lengths, "MARKDOWN SECTIONS (docs only)")
    stats(code_unit_lengths,   "CODE UNITS (SDK only)")

    # Show where each strategy's boundary falls relative to corpus
    print("\n" + "=" * 60)
    print("CHUNK SIZE ALIGNMENT WITH CORPUS")
    print("=" * 60)
    n = len(all_section_lengths)
    for strategy, size in CHUNK_SIZES.items():
        fits = sum(1 for x in all_section_lengths if x <= size)
        pct = fits * 100 // n
        print(f"  {strategy:15} ({size:>3}w cutoff) — captures {pct}% of natural units whole")

    print("\n  Interpretation:")
    print("  A strategy that captures ~50-70% of units whole")
    print("  balances completeness vs. granularity.")
    print("  Too high = chunks too large (noise). Too low = too many cuts.")

    # Show modal section length bucket
    buckets_counts = Counter()
    for length in all_section_lengths:
        if length < 100:
            buckets_counts["<100"] += 1
        elif length < 200:
            buckets_counts["100-199"] += 1
        elif length < 400:
            buckets_counts["200-399"] += 1
        elif length < 600:
            buckets_counts["400-599"] += 1
        elif length < 800:
            buckets_counts["600-799"] += 1
        elif length < 1200:
            buckets_counts["800-1199"] += 1
        else:
            buckets_counts["1200+"] += 1

    print("\n" + "=" * 60)
    print("SECTION LENGTH HISTOGRAM")
    print("=" * 60)
    for bucket in ["<100", "100-199", "200-399", "400-599", "600-799", "800-1199", "1200+"]:
        count = buckets_counts.get(bucket, 0)
        pct = count * 100 // max(len(all_section_lengths), 1)
        bar = "#" * (pct // 2)
        print(f"  {bucket:10} {count:>4} units  {pct:>3}%  {bar}")

    print("\n  naive_small  covers: <200w")
    print("  naive_medium covers: <400w")
    print("  naive_large  covers: <800w")


def analyze_document_lengths():
    """Analyze whole-document word counts — the real granularity question."""
    doc_files = list(DOCS_DIR.glob("*.md")) + list(DOCS_DIR.glob("*.txt"))
    sdk_files = list(SDK_DIR.glob("*.md")) + list(SDK_DIR.glob("*.txt"))

    doc_lengths = [word_count(f.read_text(errors="ignore")) for f in doc_files]
    sdk_lengths = [word_count(f.read_text(errors="ignore")) for f in sdk_files]
    all_lengths = doc_lengths + sdk_lengths

    print("\n" + "=" * 60)
    print("DOCUMENT LENGTH DISTRIBUTION (whole files)")
    print("=" * 60)

    for label, lengths in [("ALL FILES", all_lengths), ("DOCS", doc_lengths), ("SDK", sdk_lengths)]:
        n = len(lengths)
        s = sorted(lengths)
        print(f"\n{label} ({n} files)")
        print(f"  Median : {s[n//2]:>5} words")
        print(f"  Mean   : {sum(s)//n:>5} words")
        print(f"  P25    : {s[n//4]:>5} words")
        print(f"  P75    : {s[(3*n)//4]:>5} words")
        print(f"  P90    : {s[int(0.9*n)]:>5} words")

        buckets = [
            ("< 200w  (one naive_small chunk)",    lambda x: x < 200),
            ("200-400w (one naive_medium chunk)",   lambda x: 200 <= x < 400),
            ("400-800w (one naive_large chunk)",    lambda x: 400 <= x < 800),
            ("> 800w  (multiple chunks needed)",    lambda x: x >= 800),
        ]
        print(f"  Distribution:")
        for bl, fn in buckets:
            count = sum(1 for x in s if fn(x))
            pct = count * 100 // n
            bar = "#" * (pct // 2)
            print(f"  {bl:42} {pct:>3}%  {bar}")

    print("\n" + "=" * 60)
    print("KEY INSIGHT")
    print("=" * 60)
    all_s = sorted(all_lengths)
    n = len(all_s)
    under_200 = sum(1 for x in all_s if x < 200) * 100 // n
    under_400 = sum(1 for x in all_s if x < 400) * 100 // n
    under_800 = sum(1 for x in all_s if x < 800) * 100 // n
    print(f"  {under_200}% of documents fit entirely in one naive_small chunk (200w)")
    print(f"  {under_400}% of documents fit entirely in one naive_medium chunk (400w)")
    print(f"  {under_800}% of documents fit entirely in one naive_large chunk (800w)")
    print()
    print("  naive_large retrieves the most COMPLETE documents.")
    print("  For conceptual questions needing full-page context, this wins.")
    print("  For code questions, large chunks mix unrelated functions = noise.")


if __name__ == "__main__":
    analyze_corpus()
    analyze_document_lengths()
