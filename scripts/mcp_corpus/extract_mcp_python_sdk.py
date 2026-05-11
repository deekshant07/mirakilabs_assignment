#!/usr/bin/env python3
"""
Selectively export the MCP Python SDK repo into flat files (mirrors mcp_python_sdk_filtered).

Clone first:
  git clone https://github.com/modelcontextprotocol/python-sdk.git
  python scripts/mcp_corpus/extract_mcp_python_sdk.py --repo-root ./python-sdk --output-dir data/mcp_python_sdk_filtered

Includes:
  - README.md at repo root -> mcp_python_sdk_README.md
  - *.py under src/ and examples/ (as *.txt with path flattened), matching the
    workshop corpus rule: skip __init__.py everywhere; skip __main__.py except
    src/mcp/client/__main__.py and src/mcp/server/__main__.py
  - All README.md under examples/

Use --include-all-py to export every .py without those skips.

File counts depend on the SDK revision (example folders were renamed over time).
Pin a release tag before exporting if you need a corpus close to the bundled one.

Excludes: __pycache__, tests/, .venv, build artifacts.

Dependencies: none (stdlib only).
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

_SCRIPT_DIR = Path(__file__).resolve().parent
if str(_SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(_SCRIPT_DIR))

from mcp_corpus_utils import relpath_to_sdk_output_name

SKIP_SEGMENTS = frozenset(
    {
        "__pycache__",
        ".git",
        ".github",
        ".venv",
        "venv",
        ".ruff_cache",
        ".pytest_cache",
        "dist",
        "build",
        ".eggs",
    }
)

ALLOWED_MAIN_FILES = frozenset(
    {
        "src/mcp/client/__main__.py",
        "src/mcp/server/__main__.py",
    }
)


def should_export_py(rel_posix: str, *, include_all_py: bool) -> bool:
    if include_all_py:
        return True
    name = Path(rel_posix).name
    if name == "__init__.py":
        return False
    if name == "__main__.py":
        return rel_posix in ALLOWED_MAIN_FILES
    return True


def iter_sdk_files(repo_root: Path, *, include_all_py: bool) -> list[Path]:
    """Collect paths to export relative to repo root."""
    files: list[Path] = []

    readme_root = repo_root / "README.md"
    if readme_root.is_file():
        files.append(readme_root)

    for base_name in ("src", "examples"):
        base = repo_root / base_name
        if not base.is_dir():
            continue
        for path in base.rglob("*"):
            if path.is_dir():
                continue
            rel = path.relative_to(repo_root)
            parts = rel.parts
            if "tests" in parts or any(p in SKIP_SEGMENTS for p in parts):
                continue
            if any(p.endswith(".egg-info") for p in parts):
                continue
            if path.suffix == ".py":
                rel_posix = rel.as_posix()
                if should_export_py(rel_posix, include_all_py=include_all_py):
                    files.append(path)
            elif path.name == "README.md" and "examples" in parts:
                files.append(path)
    return sorted(set(files), key=lambda p: str(p).lower())


def main() -> None:
    ap = argparse.ArgumentParser(description="Export MCP python-sdk repo to flat corpus files.")
    ap.add_argument("--repo-root", type=Path, required=True, help="Path to cloned python-sdk repository")
    ap.add_argument("--output-dir", type=Path, default=Path("data/mcp_python_sdk_filtered"))
    ap.add_argument(
        "--include-all-py",
        action="store_true",
        help="Include __init__.py / example __main__.py (default skips to mirror assignment corpus)",
    )
    args = ap.parse_args()

    repo = args.repo_root.resolve()
    if not (repo / "src" / "mcp").is_dir():
        print("Warning: expected layout <repo-root>/src/mcp/ — check --repo-root", file=sys.stderr)

    out = args.output_dir.resolve()
    out.mkdir(parents=True, exist_ok=True)

    paths = iter_sdk_files(repo, include_all_py=args.include_all_py)
    for src in paths:
        rel_posix = src.relative_to(repo).as_posix()
        name = relpath_to_sdk_output_name(rel_posix)
        dest = out / name
        dest.write_text(src.read_text(encoding="utf-8"), encoding="utf-8")
        print(rel_posix, "->", dest.name)

    print(f"Exported {len(paths)} file(s) to {out}")


if __name__ == "__main__":
    main()
