"""Shared helpers for MCP documentation filenames and markdown noise removal."""

from __future__ import annotations

import re
from urllib.parse import urlparse


def url_to_docs_filename(url: str) -> str:
    """
    Flat filename matching existing corpus layout, e.g.:
    https://modelcontextprotocol.io/docs/learn/architecture
    -> modelcontextprotocol_io_docs_learn_architecture.md
    """
    parsed = urlparse(url.strip())
    host = (parsed.netloc or "").replace(".", "_")
    path = parsed.path.strip("/").replace("/", "_")
    if path:
        return f"{host}_{path}.md"
    return f"{host}_.md"


def clean_mcp_markdown(content: str) -> str:
    """
    Strip Mintlify / MCP docs UI noise (navigation, search chrome, on-page TOC).
    Patterns are site-specific; extend after inspecting new crawl samples.
    """
    cleaned = content

    # Home link with optional embedded image (Mintlify header)
    cleaned = re.sub(
        r"\[Model Context Protocol home page[^\]]*\]\(https://modelcontextprotocol\.io/?\)",
        "",
        cleaned,
        flags=re.DOTALL | re.IGNORECASE,
    )

    # Search UI fragments
    for pattern in (
        r"Search\.\.\.\s*\n\s*\n\s*Ctrl K\s*\n\s*\n\s*Search\.\.\.",
        r"Search\.\.\.",
        r"\bCtrl K\b",
    ):
        cleaned = re.sub(pattern, "", cleaned, flags=re.IGNORECASE)

    # "On this page" table-of-contents block (markdown list of anchor links)
    cleaned = re.sub(
        r"(?m)^On this page\s*\n\s*\n(?:- \[[^\]]+\]\([^)]+\)\s*\n)+",
        "",
        cleaned,
    )

    # Standalone Navigation / Concepts headings often left from sidebars
    cleaned = re.sub(
        r"(?m)^(Navigation|Concepts)\s*\n\s*\n",
        "",
        cleaned,
    )

    # Mintlify "Documentation Index" blockquote teaser (single-line > rows only)
    cleaned = re.sub(
        r"(?m)^> ## Documentation Index\n(?:^>[^\n]*\n)+",
        "",
        cleaned,
    )

    # Collapse excessive blank lines
    cleaned = re.sub(r"\n{3,}", "\n\n", cleaned)
    return cleaned.strip()


def relpath_to_sdk_output_name(rel_posix: str) -> str:
    """
    Map repo-relative path to flat filename under mcp_python_sdk_filtered.

    examples/fastmcp/weather_structured.py -> examples_fastmcp_weather_structured.txt
    examples/servers/simple-tool/README.md -> examples_servers_simple-tool_README.md
    README.md (repo root) -> mcp_python_sdk_README.md
    """
    rel = rel_posix.strip("/")
    if rel == "README.md":
        return "mcp_python_sdk_README.md"
    parts = rel.split("/")
    flat = "_".join(parts)
    if flat.endswith(".py"):
        return flat[:-3] + ".txt"
    return flat
