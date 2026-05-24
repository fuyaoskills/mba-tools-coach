#!/usr/bin/env python3
"""Extract MBA tool references from the source PDF on demand.

The skill keeps a compact JSON index in references/tool-index.json and avoids
copying the full PDF into the skill folder. This script lists indexed tools or
extracts the PDF pages for one selected tool.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import sys
from pathlib import Path
from typing import Any


SCRIPT_DIR = Path(__file__).resolve().parent
SKILL_DIR = SCRIPT_DIR.parent
REFERENCES_DIR = SKILL_DIR / "references"
INDEX_PATH = REFERENCES_DIR / "tool-index.json"
MANIFEST_PATH = REFERENCES_DIR / "source-manifest.json"
SOURCE_PDF_ENV_VAR = "MBA_TOOLS_PDF"


def load_json(path: Path) -> dict[str, Any]:
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError:
        raise SystemExit(f"Missing required file: {path}")
    except json.JSONDecodeError as exc:
        raise SystemExit(f"Invalid JSON in {path}: {exc}") from exc


def normalize(value: str) -> str:
    value = value.casefold()
    value = value.replace("σ", "sigma")
    return re.sub(r"[\s\W_]+", "", value, flags=re.UNICODE)


def load_index() -> dict[str, Any]:
    return load_json(INDEX_PATH)


def find_category(index: dict[str, Any], query: str) -> dict[str, Any] | None:
    target = normalize(query)
    for category in index["categories"]:
        candidates = [
            category["name"],
            str(category["order"]),
            category.get("intent", ""),
        ]
        if any(target == normalize(candidate) for candidate in candidates):
            return category
    return None


def find_tool(index: dict[str, Any], query: str) -> dict[str, Any] | None:
    target = normalize(query)
    exact_matches: list[dict[str, Any]] = []
    partial_matches: list[dict[str, Any]] = []

    for tool in index["tools"]:
        candidates = [tool["name"], tool["title"], *tool.get("aliases", [])]
        normalized = [normalize(candidate) for candidate in candidates]
        if target in normalized:
            exact_matches.append(tool)
        elif any(target and (target in candidate or candidate in target) for candidate in normalized):
            partial_matches.append(tool)

    if exact_matches:
        return exact_matches[0]
    if partial_matches:
        return partial_matches[0]
    return None


def list_tools(index: dict[str, Any], category_query: str | None = None) -> str:
    tools = index["tools"]
    heading = "All MBA tools"

    if category_query:
        category = find_category(index, category_query)
        if not category:
            names = ", ".join(c["name"] for c in index["categories"])
            raise SystemExit(f"Unknown category: {category_query}\nAvailable categories: {names}")
        tools = [tool for tool in tools if tool["category"] == category["name"]]
        heading = category["name"]

    lines = [f"# {heading}", ""]
    for tool in tools:
        lines.append(
            f"{tool['order']:03d}. {tool['name']} "
            f"({tool['category']}, pages {tool['start_page']}-{tool['end_page']})"
        )
        if tool.get("short_use_case"):
            lines.append(f"     {tool['short_use_case']}")
    return "\n".join(lines).rstrip() + "\n"


def candidate_pdf_paths(index: dict[str, Any], manifest: dict[str, Any]) -> list[Path]:
    candidates: list[Path] = []

    env_path = os.environ.get(manifest.get("source_pdf_env_var", SOURCE_PDF_ENV_VAR))
    if env_path:
        candidates.append(Path(env_path).expanduser())

    manifest_source = manifest.get("source_pdf")
    if manifest_source and manifest_source not in {"runtime-resolved", "provided-at-runtime"}:
        path = Path(manifest_source).expanduser()
        candidates.append(path if path.is_absolute() else SKILL_DIR / path)

    for raw_path in manifest.get("relative_pdf_candidates", []):
        path = Path(raw_path).expanduser()
        candidates.append(path if path.is_absolute() else SKILL_DIR / path)

    search_roots = [Path.cwd(), SKILL_DIR, SKILL_DIR / "assets", SKILL_DIR / "references"]
    try:
        search_roots.append(Path.home() / "Downloads")
    except RuntimeError:
        pass

    for root in search_roots:
        if not root.exists():
            continue
        for pattern in manifest.get("filename_patterns", []):
            candidates.extend(root.glob(pattern))

    legacy_path = index.get("source", {}).get("pdf_path")
    if legacy_path and legacy_path not in {"runtime-resolved", "provided-at-runtime"}:
        candidates.append(Path(legacy_path).expanduser())

    unique: list[Path] = []
    seen: set[str] = set()
    for candidate in candidates:
        key = str(candidate.resolve()) if candidate.exists() else str(candidate)
        if key not in seen:
            seen.add(key)
            unique.append(candidate)
    return unique


def resolve_pdf_path(index: dict[str, Any], explicit_pdf: str | None) -> Path:
    if explicit_pdf:
        pdf_path = Path(explicit_pdf).expanduser()
        if pdf_path.exists():
            return pdf_path
        raise SystemExit(f"Source PDF not found at --pdf path: {pdf_path}")

    manifest = load_json(MANIFEST_PATH)
    expected_size = manifest.get("expected_file_size_bytes")
    existing = [path for path in candidate_pdf_paths(index, manifest) if path.exists()]
    if expected_size:
        exact_size_matches = [path for path in existing if path.stat().st_size == expected_size]
        if exact_size_matches:
            return exact_size_matches[0]
    if existing:
        return existing[0]

    env_var = manifest.get("source_pdf_env_var", SOURCE_PDF_ENV_VAR)
    relative = ", ".join(manifest.get("relative_pdf_candidates", []))
    patterns = ", ".join(manifest.get("filename_patterns", []))
    raise SystemExit(
        "Source PDF not found.\n"
        f"Set {env_var} to the PDF path, pass --pdf <path>, or place the PDF at one of: {relative}.\n"
        f"Filename patterns searched in the current directory, skill directory, assets, references, and Downloads: {patterns}"
    )


def extract_pages(pdf_path: Path, start_page: int, end_page: int) -> list[tuple[int, str]]:
    try:
        import fitz  # PyMuPDF
    except ImportError as exc:
        raise SystemExit("PyMuPDF is required. Install it with: pip install pymupdf") from exc

    doc = fitz.open(pdf_path)
    if end_page > doc.page_count:
        raise SystemExit(f"Page range {start_page}-{end_page} exceeds PDF page count {doc.page_count}.")

    pages: list[tuple[int, str]] = []
    for page_number in range(start_page, end_page + 1):
        page = doc.load_page(page_number - 1)
        text = page.get_text("text")
        lines = []
        for raw_line in text.replace("\r", "").splitlines():
            line = raw_line.strip()
            if not line or line.startswith("http://wiki.mbalib.com"):
                continue
            lines.append(line)
        pages.append((page_number, "\n".join(lines).strip()))
    return pages


def render_markdown(tool: dict[str, Any], pdf_path: Path, pages: list[tuple[int, str]], max_chars: int) -> str:
    body_parts = []
    for page_number, text in pages:
        if text:
            body_parts.append(f"## Page {page_number}\n\n{text}")

    body = "\n\n".join(body_parts).strip()
    truncated = False
    if max_chars > 0 and len(body) > max_chars:
        body = body[:max_chars].rstrip()
        truncated = True

    aliases = ", ".join(tool.get("aliases", [])[:8])
    lines = [
        f"# {tool['title']}",
        "",
        f"- Tool id: `{tool['id']}`",
        f"- Category: {tool['category']}",
        f"- PDF pages: {tool['start_page']}-{tool['end_page']}",
        f"- Source PDF: `{pdf_path}`",
    ]
    if aliases:
        lines.append(f"- Aliases: {aliases}")
    if truncated:
        lines.append(f"- Note: Extract truncated to {max_chars} characters. Re-run with `--max-chars 0` for full text.")
    lines.extend(["", body, ""])
    return "\n".join(lines)


def render_json(tool: dict[str, Any], pdf_path: Path, pages: list[tuple[int, str]], max_chars: int) -> str:
    text = "\n\n".join(f"Page {page_number}\n{text}" for page_number, text in pages if text).strip()
    truncated = False
    if max_chars > 0 and len(text) > max_chars:
        text = text[:max_chars].rstrip()
        truncated = True
    payload = {
        "tool": tool,
        "source_pdf": str(pdf_path),
        "text": text,
        "truncated": truncated,
    }
    return json.dumps(payload, ensure_ascii=False, indent=2) + "\n"


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="List or extract MBA tool reference material.")
    parser.add_argument("--tool", help="Tool name or alias to extract, for example SWOT, PDCA, 杜邦分析法.")
    parser.add_argument("--category", help="Category name to list, for example 战略组织工具.")
    parser.add_argument("--list", action="store_true", help="List tools instead of extracting pages.")
    parser.add_argument("--pdf", help="Override source PDF path.")
    parser.add_argument("--format", choices=["markdown", "json"], default="markdown", help="Extraction output format.")
    parser.add_argument(
        "--max-chars",
        type=int,
        default=60000,
        help="Maximum extracted text characters; use 0 for no truncation.",
    )
    return parser


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()
    index = load_index()

    if args.list or args.category:
        sys.stdout.write(list_tools(index, args.category))
        return 0

    if not args.tool:
        parser.error("Provide --tool for extraction, or --category ... --list for listing.")

    tool = find_tool(index, args.tool)
    if not tool:
        raise SystemExit(f"Unknown tool: {args.tool}\nRun with --list to see indexed tools.")

    pdf_path = resolve_pdf_path(index, args.pdf)
    pages = extract_pages(pdf_path, int(tool["start_page"]), int(tool["end_page"]))
    if args.format == "json":
        sys.stdout.write(render_json(tool, pdf_path, pages, args.max_chars))
    else:
        sys.stdout.write(render_markdown(tool, pdf_path, pages, args.max_chars))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
