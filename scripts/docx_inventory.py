#!/usr/bin/env python3
"""Create a read-only structural inventory for a DOCX file."""

from __future__ import annotations

import argparse
import json
import re
import sys
import zipfile
from collections import Counter
from pathlib import Path
from typing import Any
from xml.etree import ElementTree as ET

NS = {
    "w": "http://schemas.openxmlformats.org/wordprocessingml/2006/main",
    "m": "http://schemas.openxmlformats.org/officeDocument/2006/math",
}

STRUCTURE_PATTERNS = {
    "cover": r"(论文题目|题\s*目|学号|姓名|导师|专业)",
    "originality_statement": r"(原创性声明|独创性声明|授权)",
    "chinese_abstract": r"摘\s*要",
    "english_abstract": r"\bAbstract\b|ABSTRACT",
    "contents": r"目录|目\s*录|contents",
    "chapter_one": r"第[一1]章",
    "references": r"参考文献",
    "acknowledgements": r"致谢",
    "appendix": r"附录",
}


def qn(prefix: str, tag: str) -> str:
    return f"{{{NS[prefix]}}}{tag}"


def read_xml(zf: zipfile.ZipFile, name: str) -> ET.Element | None:
    try:
        return ET.fromstring(zf.read(name))
    except KeyError:
        return None


def get_attr(element: ET.Element | None, attr: str) -> str | None:
    if element is None:
        return None
    return element.attrib.get(qn("w", attr))


def paragraph_text(paragraph: ET.Element) -> str:
    chunks: list[str] = []
    for node in paragraph.iter():
        if node.tag == qn("w", "t") and node.text:
            chunks.append(node.text)
        elif node.tag == qn("w", "tab"):
            chunks.append("\t")
        elif node.tag == qn("w", "br"):
            chunks.append("\n")
    return "".join(chunks).strip()


def parse_styles(root: ET.Element | None) -> dict[str, dict[str, str | None]]:
    styles: dict[str, dict[str, str | None]] = {}
    if root is None:
        return styles
    for style in root.findall("w:style", NS):
        style_id = get_attr(style, "styleId")
        if not style_id:
            continue
        name = get_attr(style.find("w:name", NS), "val")
        outline_level = None
        ppr = style.find("w:pPr", NS)
        if ppr is not None:
            outline_level = get_attr(ppr.find("w:outlineLvl", NS), "val")
        styles[style_id] = {"name": name, "outline_level": outline_level}
    return styles


def paragraph_style(paragraph: ET.Element, styles: dict[str, dict[str, str | None]]) -> dict[str, str | None]:
    ppr = paragraph.find("w:pPr", NS)
    style_id = None
    outline_level = None
    if ppr is not None:
        style_id = get_attr(ppr.find("w:pStyle", NS), "val")
        outline_level = get_attr(ppr.find("w:outlineLvl", NS), "val")
    style = styles.get(style_id or "", {})
    return {
        "style_id": style_id,
        "style_name": style.get("name"),
        "outline_level": outline_level or style.get("outline_level"),
    }


def inventory(path: Path, preview_limit: int) -> dict[str, Any]:
    if path.suffix.lower() != ".docx":
        raise ValueError(f"Only .docx files are supported: {path}")

    with zipfile.ZipFile(path) as zf:
        names = set(zf.namelist())
        document = read_xml(zf, "word/document.xml")
        if document is None:
            raise ValueError(f"Missing word/document.xml in {path}")
        styles = parse_styles(read_xml(zf, "word/styles.xml"))

        paragraphs = document.findall(".//w:p", NS)
        paragraph_rows = []
        style_counts: Counter[str] = Counter()
        headings = []
        all_text_parts = []

        for index, paragraph in enumerate(paragraphs, start=1):
            text = paragraph_text(paragraph)
            style_info = paragraph_style(paragraph, styles)
            style_label = style_info["style_name"] or style_info["style_id"] or "(none)"
            if text:
                style_counts[style_label] += 1
                all_text_parts.append(text)
            row = {
                "index": index,
                "style_id": style_info["style_id"],
                "style_name": style_info["style_name"],
                "outline_level": style_info["outline_level"],
                "text": text[:180],
            }
            if len(paragraph_rows) < preview_limit and text:
                paragraph_rows.append(row)
            style_id = style_info["style_id"] or ""
            style_name = style_info["style_name"] or ""
            if text and (style_info["outline_level"] is not None or "heading" in style_id.lower() or "标题" in style_name):
                headings.append(row)

        all_text = "\n".join(all_text_parts)
        structure_hits = {
            key: bool(re.search(pattern, all_text, flags=re.IGNORECASE))
            for key, pattern in STRUCTURE_PATTERNS.items()
        }

        return {
            "path": str(path),
            "file_size_bytes": path.stat().st_size,
            "paragraph_count": len(paragraphs),
            "nonempty_paragraph_count": len(all_text_parts),
            "table_count": len(document.findall(".//w:tbl", NS)),
            "equation_count": len(document.findall(".//m:oMath", NS)) + len(document.findall(".//m:oMathPara", NS)),
            "section_count": len(document.findall(".//w:sectPr", NS)),
            "footnote_count": count_note_items(zf, "word/footnotes.xml"),
            "endnote_count": count_note_items(zf, "word/endnotes.xml"),
            "header_files": sorted(name for name in names if name.startswith("word/header") and name.endswith(".xml")),
            "footer_files": sorted(name for name in names if name.startswith("word/footer") and name.endswith(".xml")),
            "style_counts": dict(style_counts.most_common()),
            "structure_hits": structure_hits,
            "headings_preview": headings[:preview_limit],
            "paragraph_preview": paragraph_rows,
        }


def count_note_items(zf: zipfile.ZipFile, name: str) -> int:
    root = read_xml(zf, name)
    if root is None:
        return 0
    tag = "footnote" if "footnote" in name else "endnote"
    return len(root.findall(f"w:{tag}", NS))


def main() -> int:
    parser = argparse.ArgumentParser(description="Create a read-only DOCX structure inventory.")
    parser.add_argument("docx", type=Path, help="Path to a .docx file")
    parser.add_argument("--output", "-o", type=Path, help="Optional JSON output path")
    parser.add_argument("--preview-limit", type=int, default=80, help="Number of paragraphs/headings to preview")
    args = parser.parse_args()

    try:
        result = inventory(args.docx, args.preview_limit)
    except Exception as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1

    payload = json.dumps(result, ensure_ascii=False, indent=2)
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(payload + "\n", encoding="utf-8")
    else:
        print(payload)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
