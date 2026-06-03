#!/usr/bin/env python3
"""Format a CJLU master's thesis DOCX by patching a source-copy output."""

from __future__ import annotations

import argparse
import copy
import json
import re
import shutil
import zipfile
from collections import Counter
from datetime import datetime
from pathlib import Path
from typing import Any

from lxml import etree

try:
    from validate_formatted_docx import validate_docx
except ImportError:  # pragma: no cover - direct fallback for unusual launch contexts
    validate_docx = None

try:
    from make_wps_final_checklist import make_checklist
except ImportError:  # pragma: no cover - direct fallback for unusual launch contexts
    make_checklist = None

W = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"
M = "http://schemas.openxmlformats.org/officeDocument/2006/math"
NS = {"w": W, "m": M}

STYLE_HEADING_1 = "12"
STYLE_HEADING_2 = "13"
STYLE_HEADING_3 = "14"
STYLE_PRE_POST = "15"
STYLE_BODY = "16"
THREE_SIZE = 32
FOUR_SIZE = 28
THIRTEEN_PT_SIZE = 26
SMALL_FOUR_SIZE = 24
FIVE_SIZE = 21
SMALL_FIVE_SIZE = 18
TABLE_FONT_SIZE_HALF_POINTS = 22
TABLE_NOTE_SIZE_HALF_POINTS = 21
SINGLE_LINE_SPACING = 240
LINE_16PT = 320
LINE_20PT = 400
PT_3_TWIPS = 60
PT_6_TWIPS = 120
PT_12_TWIPS = 240
PT_18_TWIPS = 360
PT_24_TWIPS = 480
BORDER_1PT_EIGHTHS = 8
BORDER_1_5PT_EIGHTHS = 12

COVERAGE_ROWS = [
    ("New output file, original unchanged", "automatic"),
    ("Chinese cover", "audit + user-content + wps-confirm"),
    ("English title page", "audit + user-content + wps-confirm"),
    ("Originality statement and authorization", "audit + user-content"),
    ("Template explanatory/example text", "audit + user-content + wps-confirm"),
    ("Chinese front information page", "audit + user-content + wps-confirm"),
    ("Chinese abstract title/body", "automatic"),
    ("Chinese keywords/classification", "automatic + audit"),
    ("English abstract title/body", "automatic"),
    ("English keywords/classification", "automatic + audit"),
    ("Table of contents", "automatic + wps-confirm"),
    ("Unresolved fields and bookmarks", "audit + wps-confirm"),
    ("Figure/table list", "automatic when present + wps-confirm"),
    ("Symbols and abbreviations list", "automatic when present"),
    ("Chapter headings", "automatic"),
    ("First-level section headings", "automatic"),
    ("Second-level section headings", "automatic"),
    ("In-section headings", "automatic"),
    ("Body paragraphs", "automatic"),
    ("Figure captions", "automatic"),
    ("Figure numbering consistency", "audit"),
    ("Figure placement and relationship to text", "audit + wps-confirm"),
    ("Figure notes", "automatic"),
    ("Text inside figures", "audit + wps-confirm"),
    ("Map and figure compliance", "audit + user-content"),
    ("Table captions", "automatic"),
    ("Table numbering consistency", "audit"),
    ("Table placement and relationship to text", "audit + wps-confirm"),
    ("Table body text", "automatic"),
    ("Table semantic structure", "audit + user-content"),
    ("Table borders", "automatic"),
    ("Table notes", "automatic"),
    ("Continuation table repeat header", "automatic + wps-confirm"),
    ("Explicit continuation label `续`", "wps-confirm"),
    ("Displayed equations", "automatic where detectable"),
    ("Equation numbering", "audit + wps-confirm"),
    ("Equation numbering consistency", "audit"),
    ("Footnotes", "automatic when present"),
    ("In-text citation markers", "automatic + audit"),
    ("Reference heading", "automatic"),
    ("Reference entries", "automatic"),
    ("Reference type-specific examples", "audit + user-content"),
    ("Reference order and GB/T 7714 punctuation", "audit + user-content"),
    ("Appendices", "automatic when present + audit"),
    ("Conclusion or concluding remarks", "automatic + audit + user-content"),
    ("Acknowledgements", "automatic"),
    ("Acknowledgements one-page limit", "audit + wps-confirm"),
    ("Author biography", "automatic + audit"),
    ("Author biography required facts", "audit + user-content"),
    ("Headers/footers", "audit + wps-confirm"),
    ("Page-number restarts", "audit + wps-confirm"),
    ("PDF export", "wps-confirm"),
]


def qn(tag: str) -> str:
    return f"{{{W}}}{tag}"


def ensure(parent: etree._Element, child_tag: str, before: str | None = None) -> etree._Element:
    child = parent.find(f"w:{child_tag}", namespaces=NS)
    if child is not None:
        return child
    child = etree.Element(qn(child_tag))
    if before:
        for idx, existing in enumerate(parent):
            if existing.tag == qn(before):
                parent.insert(idx, child)
                return child
    parent.append(child)
    return child


def paragraph_text(paragraph: etree._Element) -> str:
    parts: list[str] = []
    for node in paragraph.iter():
        if node.tag == qn("t") and node.text:
            parts.append(node.text)
        elif node.tag == qn("tab"):
            parts.append("\t")
        elif node.tag == qn("br"):
            parts.append("\n")
    return "".join(parts).strip()


def ppr(paragraph: etree._Element) -> etree._Element:
    existing = paragraph.find("w:pPr", namespaces=NS)
    if existing is not None:
        return existing
    existing = etree.Element(qn("pPr"))
    paragraph.insert(0, existing)
    return existing


def set_style(paragraph: etree._Element, style_id: str) -> bool:
    props = ppr(paragraph)
    pstyle = props.find("w:pStyle", namespaces=NS)
    old = pstyle.get(qn("val")) if pstyle is not None else None
    if pstyle is None:
        pstyle = etree.Element(qn("pStyle"))
        props.insert(0, pstyle)
    pstyle.set(qn("val"), style_id)
    return old != style_id


def remove_paragraph_numbering(paragraph: etree._Element) -> bool:
    props = ppr(paragraph)
    num_pr = props.find("w:numPr", namespaces=NS)
    if num_pr is None:
        return False
    props.remove(num_pr)
    return True


def set_alignment(paragraph: etree._Element, value: str) -> None:
    jc = ensure(ppr(paragraph), "jc")
    jc.set(qn("val"), value)


def set_spacing(paragraph: etree._Element, *, line: int = 400, rule: str = "exact", before: int | None = None, after: int | None = None) -> None:
    spacing = ensure(ppr(paragraph), "spacing")
    spacing.set(qn("line"), str(line))
    spacing.set(qn("lineRule"), rule)
    if before is not None:
        spacing.set(qn("before"), str(before))
    if after is not None:
        spacing.set(qn("after"), str(after))


def set_indent(
    paragraph: etree._Element,
    *,
    first_line: int | None = None,
    first_line_chars: int | None = None,
    left: int | None = None,
    hanging: int | None = None,
    hanging_chars: int | None = None,
) -> None:
    ind = ensure(ppr(paragraph), "ind")
    for attr in ["firstLine", "firstLineChars", "left", "hanging", "hangingChars"]:
        ind.attrib.pop(qn(attr), None)
    if first_line is not None:
        ind.set(qn("firstLine"), str(first_line))
    if first_line_chars is not None:
        ind.set(qn("firstLineChars"), str(first_line_chars))
    if left is not None:
        ind.set(qn("left"), str(left))
    if hanging is not None:
        ind.set(qn("hanging"), str(hanging))
    if hanging_chars is not None:
        ind.set(qn("hangingChars"), str(hanging_chars))


def paragraph_mark_rpr(paragraph: etree._Element) -> etree._Element:
    props = ppr(paragraph)
    return ensure(props, "rPr")


def make_run(text: str, *, east_asia: str = "宋体", ascii_font: str = "Times New Roman", size_half_points: int = SMALL_FOUR_SIZE, bold: bool | None = None) -> etree._Element:
    run = etree.Element(qn("r"))
    set_run_font(run, east_asia=east_asia, ascii_font=ascii_font, size_half_points=size_half_points, bold=bold)
    t = etree.Element(qn("t"))
    t.text = text
    if text.startswith(" ") or text.endswith(" "):
        t.set("{http://www.w3.org/XML/1998/namespace}space", "preserve")
    run.append(t)
    return run


def replace_paragraph_runs(paragraph: etree._Element, runs: list[etree._Element]) -> None:
    insertion_index = 0
    if paragraph.find("w:pPr", namespaces=NS) is not None:
        insertion_index = 1
    for child in list(paragraph):
        if child.tag == qn("r"):
            paragraph.remove(child)
    for offset, run in enumerate(runs):
        paragraph.insert(insertion_index + offset, run)


def clone_text_run(run: etree._Element, text: str, *, superscript: bool = False) -> etree._Element:
    new_run = etree.Element(qn("r"))
    rpr = run.find("w:rPr", namespaces=NS)
    if rpr is not None:
        new_run.append(copy.deepcopy(rpr))
    if superscript:
        props = new_run.find("w:rPr", namespaces=NS)
        if props is None:
            props = etree.Element(qn("rPr"))
            new_run.insert(0, props)
        vert = props.find("w:vertAlign", namespaces=NS)
        if vert is None:
            vert = etree.Element(qn("vertAlign"))
            props.append(vert)
        vert.set(qn("val"), "superscript")
    t = etree.Element(qn("t"))
    t.text = text
    if text.startswith(" ") or text.endswith(" "):
        t.set("{http://www.w3.org/XML/1998/namespace}space", "preserve")
    new_run.append(t)
    return new_run


def apply_citation_superscript(paragraph: etree._Element) -> int:
    text_runs: list[tuple[etree._Element, str, int, int]] = []
    combined_parts: list[str] = []
    cursor = 0
    for run in paragraph.xpath("./w:r[.//w:t]", namespaces=NS):
        run_text = "".join(run.xpath(".//w:t/text()", namespaces=NS))
        if not run_text:
            continue
        start = cursor
        end = start + len(run_text)
        text_runs.append((run, run_text, start, end))
        combined_parts.append(run_text)
        cursor = end
    combined = "".join(combined_parts)
    matches = list(re.finditer(r"\[\d+(?:[-,，]\s*\d+)*\]", combined))
    if not matches:
        return 0

    citation_ranges = [(match.start(), match.end()) for match in matches]

    def is_citation_span(start: int, end: int) -> bool:
        return any(range_start <= start and end <= range_end for range_start, range_end in citation_ranges)

    replaced = 0
    for run, run_text, run_start, run_end in text_runs:
        boundaries = {run_start, run_end}
        for range_start, range_end in citation_ranges:
            if run_start < range_start < run_end:
                boundaries.add(range_start)
            if run_start < range_end < run_end:
                boundaries.add(range_end)
        sorted_boundaries = sorted(boundaries)
        if len(sorted_boundaries) == 2 and not is_citation_span(run_start, run_end):
            continue
        insert_at = paragraph.index(run)
        new_runs: list[etree._Element] = []
        for start, end in zip(sorted_boundaries, sorted_boundaries[1:]):
            if start == end:
                continue
            segment = run_text[start - run_start:end - run_start]
            new_runs.append(clone_text_run(run, segment, superscript=is_citation_span(start, end)))
        paragraph.remove(run)
        for offset, new_run in enumerate(new_runs):
            paragraph.insert(insert_at + offset, new_run)
        replaced += 1
    return len(matches) if replaced else 0


def set_paragraph_font(paragraph: etree._Element, *, east_asia: str = "宋体", ascii_font: str = "Times New Roman", size_half_points: int = 22, bold: bool | None = None) -> None:
    rpr = paragraph_mark_rpr(paragraph)
    fonts = ensure(rpr, "rFonts")
    fonts.set(qn("eastAsia"), east_asia)
    fonts.set(qn("ascii"), ascii_font)
    fonts.set(qn("hAnsi"), ascii_font)
    sz = ensure(rpr, "sz")
    sz.set(qn("val"), str(size_half_points))
    sz_cs = ensure(rpr, "szCs")
    sz_cs.set(qn("val"), str(size_half_points))
    if bold is True:
        ensure(rpr, "b")
    elif bold is False:
        for tag in ["b", "bCs"]:
            node = rpr.find(f"w:{tag}", namespaces=NS)
            if node is not None:
                rpr.remove(node)


def style_id(paragraph: etree._Element) -> str | None:
    pstyle = paragraph.find("w:pPr/w:pStyle", namespaces=NS)
    return pstyle.get(qn("val")) if pstyle is not None else None


def classify(text: str, zone: str) -> str:
    clean = text.strip()
    if not clean:
        return "empty"
    if re.fullmatch(r"摘\s*要|目\s*录|图和附表清单|插图清单|附表清单|符号和缩略语说明", clean):
        return "front_title_cn"
    if re.fullmatch(r"Abstract", clean, flags=re.IGNORECASE):
        return "front_title_en"
    if re.fullmatch(r"参考文献|致\s*谢|作者简历", clean) or re.fullmatch(r"附录[A-ZＡ-Ｚ]?\s*.*", clean):
        return "post_title"
    if re.match(r"关键词[:：]|分类号[:：]", clean):
        return "keyword_cn"
    if re.match(r"Keywords[:：]|Classification[:：]", clean, flags=re.IGNORECASE):
        return "keyword_en"
    if re.match(r"第[0-9一二三四五六七八九十]+章\s+", clean):
        return "heading1"
    if re.match(r"\d+\.\d+\.\d+[\s　]", clean):
        return "heading3"
    if re.match(r"\d+\.\d+[\s　]", clean):
        return "heading2"
    if re.match(r"（\d+）|[0-9]+）", clean):
        return "inline_heading"
    if re.match(r"[图表]\s*\d+([.-]\d+)?\s+", clean) and len(clean) <= 90:
        return "caption"
    if re.match(r"注[:：]", clean):
        return "note"
    if zone == "references":
        return "reference_entry"
    if zone in {"main", "acknowledgements", "appendix", "author_bio", "front_body"}:
        return "body"
    return "other"


def update_fields_on_open(settings_xml: bytes | None) -> tuple[bytes | None, bool]:
    if settings_xml is None:
        return None, False
    root = etree.fromstring(settings_xml)
    node = root.find("w:updateFields", namespaces=NS)
    changed = False
    if node is None:
        node = etree.Element(qn("updateFields"))
        root.append(node)
        changed = True
    if node.get(qn("val")) != "true":
        node.set(qn("val"), "true")
        changed = True
    return etree.tostring(root, xml_declaration=True, encoding="UTF-8", standalone="yes"), changed


def xml_text(xml_bytes: bytes) -> str:
    root = etree.fromstring(xml_bytes)
    return "".join(root.xpath(".//w:t/text()", namespaces=NS))


def xml_instr_text(xml_bytes: bytes) -> str:
    root = etree.fromstring(xml_bytes)
    values = root.xpath(".//w:instrText/text()", namespaces=NS)
    values.extend(root.xpath(".//w:fldSimple/@w:instr", namespaces=NS))
    return "\n".join(values)


def structure_hits(all_text: str) -> dict[str, bool]:
    patterns = {
        "cover": r"(论文题目|题\s*目|学号|姓名|导师|专业)",
        "english_title_page": r"A Dissertation Submitted to|In Partial Fulfillment|For The Degree",
        "front_info_page": r"中图分类号|学校代码|UDC|密级",
        "originality_statement": r"(原创性声明|独创性声明|授权)",
        "chinese_abstract": r"摘\s*要",
        "chinese_keywords": r"关键词[:：]",
        "chinese_classification": r"分类号[:：]",
        "english_abstract": r"\bAbstract\b|ABSTRACT",
        "english_keywords": r"Keywords[:：]",
        "english_classification": r"Classification[:：]",
        "contents": r"目录|目\s*录|contents",
        "figure_table_list": r"图和附表清单|插图清单|附表清单",
        "symbols_abbrev": r"符号和缩略语说明",
        "chapter_one": r"第[一1]章",
        "references": r"参考文献",
        "conclusion": r"结\s*论|结\s*语",
        "acknowledgements": r"致\s*谢",
        "appendix": r"附录",
        "author_bio": r"作者简历|作者简介",
    }
    return {key: bool(re.search(pattern, all_text, flags=re.IGNORECASE)) for key, pattern in patterns.items()}


def apply_body_format(paragraph: etree._Element, style_changes: Counter[str], key: str = "body_run_font_size") -> None:
    set_alignment(paragraph, "both")
    set_indent(paragraph, first_line_chars=200)
    set_spacing(paragraph, line=LINE_20PT, rule="exact")
    if normalize_paragraph_runs(paragraph, size_half_points=SMALL_FOUR_SIZE):
        style_changes[key] += 1


def apply_front_or_post_title(paragraph: etree._Element, style_changes: Counter[str], *, english: bool = False) -> None:
    remove_paragraph_numbering(paragraph)
    set_alignment(paragraph, "center")
    set_indent(paragraph, first_line=0)
    set_spacing(paragraph, line=SINGLE_LINE_SPACING, rule="auto", before=PT_24_TWIPS, after=PT_18_TWIPS)
    font = "Arial" if english else "黑体"
    if normalize_paragraph_runs(paragraph, size_half_points=THREE_SIZE, east_asia=font, ascii_font=font, bold=True):
        style_changes["front_post_title_format"] += 1


def paragraph_has_equation(paragraph: etree._Element) -> bool:
    return bool(paragraph.xpath(".//m:oMath|.//m:oMathPara", namespaces=NS))


def apply_keyword_format(paragraph: etree._Element, text: str, *, english: bool) -> None:
    separator = "：" if "：" in text else ":" if ":" in text else ""
    if separator:
        label, value = text.split(separator, 1)
        label_text = label + separator
        value_text = value
    else:
        label_text = text
        value_text = ""
    if english:
        runs = [
            make_run(label_text, east_asia="Times New Roman", ascii_font="Times New Roman", size_half_points=SMALL_FOUR_SIZE, bold=True),
            make_run(value_text, east_asia="Times New Roman", ascii_font="Times New Roman", size_half_points=SMALL_FOUR_SIZE, bold=False),
        ]
    else:
        runs = [
            make_run(label_text, east_asia="黑体", ascii_font="Times New Roman", size_half_points=SMALL_FOUR_SIZE, bold=True),
            make_run(value_text, east_asia="宋体", ascii_font="Times New Roman", size_half_points=SMALL_FOUR_SIZE, bold=False),
        ]
    replace_paragraph_runs(paragraph, runs)
    set_paragraph_font(paragraph, east_asia="宋体" if not english else "Times New Roman", ascii_font="Times New Roman", size_half_points=SMALL_FOUR_SIZE, bold=None)


def patch_document(document_xml: bytes) -> tuple[bytes, dict[str, Any]]:
    root = etree.fromstring(document_xml)
    body = root.find("w:body", namespaces=NS)
    if body is None:
        raise ValueError("DOCX is missing word/document.xml body")

    counts: Counter[str] = Counter()
    style_changes: Counter[str] = Counter()
    all_text_parts: list[str] = []
    zone = "front"
    heading_samples: list[str] = []
    unresolved: list[str] = []
    template_instruction_hits = 0

    for child in body:
        if child.tag != qn("p"):
            continue
        text = paragraph_text(child)
        if text:
            all_text_parts.append(text)
        if style_id(child) in {"3", "6", "7"}:
            counts["toc_entry"] += 1
        if re.search(r"二号字|三号字|小三号|行距|表格居中|保留原格式", text):
            template_instruction_hits += 1

        if re.fullmatch(r"摘\s*要|Abstract|目\s*录|图和附表清单|插图清单|附表清单|符号和缩略语说明", text, flags=re.IGNORECASE):
            zone = "front_body"
        elif re.match(r"第[0-9一二三四五六七八九十]+章\s+", text):
            zone = "main"
        elif re.fullmatch(r"参考文献", text):
            zone = "references"
        elif re.fullmatch(r"致\s*谢", text):
            zone = "acknowledgements"
        elif re.fullmatch(r"作者简历", text):
            zone = "author_bio"
        elif re.fullmatch(r"附录.*", text):
            zone = "appendix"

        kind = classify(text, zone)
        counts[kind] += 1

        if paragraph_has_equation(child):
            set_alignment(child, "center")
            set_indent(child, first_line=0)
            set_spacing(child, line=SINGLE_LINE_SPACING, rule="auto", before=PT_6_TWIPS, after=PT_6_TWIPS)
            style_changes["equation_paragraph"] += 1
            continue

        if kind == "heading1":
            if set_style(child, STYLE_HEADING_1):
                style_changes["heading1"] += 1
            if remove_paragraph_numbering(child):
                style_changes["removed_heading_numbering"] += 1
            set_alignment(child, "center")
            set_indent(child, first_line=0)
            set_spacing(child, line=SINGLE_LINE_SPACING, rule="auto", before=PT_24_TWIPS, after=PT_18_TWIPS)
            normalize_paragraph_runs(child, size_half_points=THREE_SIZE, east_asia="黑体", ascii_font="Arial", bold=True)
            style_changes["heading1_direct_format"] += 1
            if len(heading_samples) < 12:
                heading_samples.append(text)
        elif kind == "heading2":
            if set_style(child, STYLE_HEADING_2):
                style_changes["heading2"] += 1
            if remove_paragraph_numbering(child):
                style_changes["removed_heading_numbering"] += 1
            set_alignment(child, "left")
            set_indent(child, first_line=0)
            set_spacing(child, line=LINE_20PT, rule="exact", before=PT_24_TWIPS, after=PT_6_TWIPS)
            normalize_paragraph_runs(child, size_half_points=FOUR_SIZE, east_asia="黑体", ascii_font="Arial", bold=True)
            style_changes["heading2_direct_format"] += 1
            if len(heading_samples) < 12:
                heading_samples.append(text)
        elif kind == "heading3":
            if set_style(child, STYLE_HEADING_3):
                style_changes["heading3"] += 1
            if remove_paragraph_numbering(child):
                style_changes["removed_heading_numbering"] += 1
            set_alignment(child, "left")
            set_indent(child, first_line=0)
            set_spacing(child, line=LINE_20PT, rule="exact", before=PT_12_TWIPS, after=PT_6_TWIPS)
            normalize_paragraph_runs(child, size_half_points=THIRTEEN_PT_SIZE, east_asia="黑体", ascii_font="Arial", bold=True)
            style_changes["heading3_direct_format"] += 1
            if len(heading_samples) < 12:
                heading_samples.append(text)
        elif kind == "inline_heading":
            remove_paragraph_numbering(child)
            set_alignment(child, "left")
            set_indent(child, first_line=0)
            set_spacing(child, line=LINE_20PT, rule="exact")
            normalize_paragraph_runs(child, size_half_points=SMALL_FOUR_SIZE, bold=True)
            style_changes["inline_heading"] += 1
        elif kind in {"front_title_cn", "front_title_en", "post_title"}:
            if set_style(child, STYLE_PRE_POST):
                style_changes[kind] += 1
            apply_front_or_post_title(child, style_changes, english=(kind == "front_title_en"))
        elif kind == "caption":
            # Template-like caption formatting without introducing auto-numbering.
            remove_paragraph_numbering(child)
            set_alignment(child, "center")
            set_indent(child, first_line=0)
            set_spacing(child, line=SINGLE_LINE_SPACING, rule="auto", before=PT_6_TWIPS, after=PT_12_TWIPS)
            caption_size = 22
            if text.lstrip().startswith("表"):
                style_changes["table_caption_direct_format"] += 1
            else:
                style_changes["figure_caption_direct_format"] += 1
            set_paragraph_font(child, east_asia="宋体", ascii_font="Times New Roman", size_half_points=caption_size, bold=False)
            if normalize_paragraph_runs(child, size_half_points=caption_size):
                style_changes["caption_run_font_size"] += 1
            style_changes["caption_direct_format"] += 1
        elif kind == "note":
            remove_paragraph_numbering(child)
            set_alignment(child, "both")
            set_indent(child, first_line_chars=200)
            set_spacing(child, line=SINGLE_LINE_SPACING, rule="auto", before=PT_6_TWIPS, after=PT_12_TWIPS)
            set_paragraph_font(child, east_asia="宋体", ascii_font="Times New Roman", size_half_points=TABLE_NOTE_SIZE_HALF_POINTS, bold=False)
            if normalize_paragraph_runs(child, size_half_points=TABLE_NOTE_SIZE_HALF_POINTS):
                style_changes["note_run_font_size"] += 1
            style_changes["note_direct_format"] += 1
        elif kind in {"keyword_cn", "keyword_en"}:
            remove_paragraph_numbering(child)
            set_alignment(child, "left")
            set_indent(child, first_line=0)
            set_spacing(child, line=LINE_20PT, rule="exact", before=LINE_20PT if kind == "keyword_cn" else LINE_20PT, after=0)
            apply_keyword_format(child, text, english=(kind == "keyword_en"))
            style_changes[kind] += 1
        elif kind == "body":
            if text and style_id(child) not in {STYLE_HEADING_1, STYLE_HEADING_2, STYLE_HEADING_3, STYLE_BODY}:
                if set_style(child, STYLE_BODY):
                    style_changes["body"] += 1
            apply_body_format(child, style_changes)
        elif kind == "reference_entry":
            if text and style_id(child) not in {STYLE_PRE_POST}:
                if set_style(child, STYLE_BODY):
                    style_changes["reference_entry"] += 1
                set_alignment(child, "both")
                set_indent(child, first_line=0, hanging_chars=200)
                set_spacing(child, line=LINE_16PT, rule="exact", before=PT_3_TWIPS, after=0)
                if normalize_paragraph_runs(child, size_half_points=FIVE_SIZE):
                    style_changes["reference_run_font_size"] += 1

        if zone != "references" and text:
            citation_count = apply_citation_superscript(child)
            if citation_count:
                style_changes["citation_superscript"] += citation_count

    table_meta = normalize_tables(body)
    style_changes.update(table_meta["style_changes"])

    if template_instruction_hits:
        unresolved.append("检测到封面或前置页仍含模板说明性文字/气泡，建议在 WPS 中确认后删除；本脚本未自动删除，避免误删真实内容。")
    all_doc_text = "\n".join(root.xpath(".//w:t/text()", namespaces=NS))
    hits = structure_hits(all_doc_text)
    if counts.get("toc_entry") or root.xpath('.//w:pStyle[@w:val="3" or @w:val="6" or @w:val="7"]', namespaces=NS):
        hits["contents"] = True
    for key, message in [
        ("chinese_classification", "未检测到中文分类号；如果学校提交版本要求分类号，需要用户提供真实分类号。"),
        ("english_classification", "未检测到英文 Classification；如果学校提交版本要求英文分类号，需要用户提供真实内容。"),
        ("author_bio", "未检测到作者简历；模板包含作者简历页，如提交要求保留，需要用户提供真实内容。"),
    ]:
        if not hits.get(key):
            unresolved.append(message)
    if not hits.get("appendix"):
        unresolved.append("未检测到附录；如果论文不需要附录，可标记为不适用。")

    payload = etree.tostring(root, xml_declaration=True, encoding="UTF-8", standalone="yes")
    meta = {
        "paragraph_classes": dict(counts),
        "style_changes": dict(style_changes),
        "structure_hits": hits,
        "heading_samples": heading_samples,
        "template_instruction_hits": template_instruction_hits,
        "table_summary": {key: value for key, value in table_meta.items() if key != "style_changes"},
        "unresolved": unresolved,
    }
    return payload, meta


def column_count(table: etree._Element) -> int:
    counts = []
    for row in table.xpath("./w:tr", namespaces=NS):
        count = 0
        for cell in row.xpath("./w:tc", namespaces=NS):
            grid_span = cell.find("w:tcPr/w:gridSpan", namespaces=NS)
            if grid_span is not None and grid_span.get(qn("val")):
                count += int(grid_span.get(qn("val")))
            else:
                count += 1
        if count:
            counts.append(count)
    return max(counts) if counts else 0


def table_text(table: etree._Element) -> str:
    return "".join(table.xpath(".//w:t/text()", namespaces=NS)).strip()


def set_run_font(run: etree._Element, *, east_asia: str, ascii_font: str, size_half_points: int, bold: bool | None = None) -> bool:
    changed = False
    rpr = run.find("w:rPr", namespaces=NS)
    if rpr is None:
        rpr = etree.Element(qn("rPr"))
        run.insert(0, rpr)
        changed = True
    fonts = rpr.find("w:rFonts", namespaces=NS)
    if fonts is None:
        fonts = etree.Element(qn("rFonts"))
        rpr.insert(0, fonts)
        changed = True
    for attr, value in [("eastAsia", east_asia), ("ascii", ascii_font), ("hAnsi", ascii_font), ("cs", ascii_font)]:
        if fonts.get(qn(attr)) != value:
            fonts.set(qn(attr), value)
            changed = True
    for tag in ["sz", "szCs"]:
        node = rpr.find(f"w:{tag}", namespaces=NS)
        if node is None:
            node = etree.Element(qn(tag))
            rpr.append(node)
            changed = True
        if node.get(qn("val")) != str(size_half_points):
            node.set(qn("val"), str(size_half_points))
            changed = True
    if bold is not None:
        b = rpr.find("w:b", namespaces=NS)
        if bold and b is None:
            rpr.append(etree.Element(qn("b")))
            changed = True
        elif not bold and b is not None:
            rpr.remove(b)
            changed = True
    return changed


def normalize_paragraph_runs(paragraph: etree._Element, *, size_half_points: int, east_asia: str = "宋体", ascii_font: str = "Times New Roman", bold: bool | None = None) -> bool:
    changed = False
    for run in paragraph.xpath("./w:r", namespaces=NS):
        if set_run_font(run, east_asia=east_asia, ascii_font=ascii_font, size_half_points=size_half_points, bold=bold):
            changed = True
    set_paragraph_font(paragraph, east_asia=east_asia, ascii_font=ascii_font, size_half_points=size_half_points, bold=bold)
    return changed


def ensure_tbl_pr(table: etree._Element) -> etree._Element:
    tbl_pr = table.find("w:tblPr", namespaces=NS)
    if tbl_pr is None:
        tbl_pr = etree.Element(qn("tblPr"))
        table.insert(0, tbl_pr)
    return tbl_pr


def set_table_alignment(table: etree._Element, value: str = "center") -> None:
    tbl_pr = ensure_tbl_pr(table)
    jc = tbl_pr.find("w:jc", namespaces=NS)
    if jc is None:
        jc = etree.Element(qn("jc"))
        tbl_pr.append(jc)
    jc.set(qn("val"), value)


def set_table_cell_margins(table: etree._Element, margin_twips: int = 80) -> None:
    tbl_pr = ensure_tbl_pr(table)
    margins = tbl_pr.find("w:tblCellMar", namespaces=NS)
    if margins is None:
        margins = etree.Element(qn("tblCellMar"))
        tbl_pr.append(margins)
    for side in ["top", "left", "bottom", "right"]:
        node = margins.find(f"w:{side}", namespaces=NS)
        if node is None:
            node = etree.Element(qn(side))
            margins.append(node)
        node.set(qn("w"), str(margin_twips))
        node.set(qn("type"), "dxa")


def set_border(border_parent: etree._Element, name: str, *, value: str = "single", size_eighths: int = BORDER_1PT_EIGHTHS) -> None:
    border = border_parent.find(f"w:{name}", namespaces=NS)
    if border is None:
        border = etree.Element(qn(name))
        border_parent.append(border)
    border.set(qn("val"), value)
    if value != "nil":
        border.set(qn("sz"), str(size_eighths))
        border.set(qn("space"), "0")
        border.set(qn("color"), "auto")


def set_table_borders(table: etree._Element) -> None:
    tbl_pr = ensure_tbl_pr(table)
    borders = tbl_pr.find("w:tblBorders", namespaces=NS)
    if borders is None:
        borders = etree.Element(qn("tblBorders"))
        tbl_pr.append(borders)
    set_border(borders, "top", size_eighths=BORDER_1_5PT_EIGHTHS)
    set_border(borders, "bottom", size_eighths=BORDER_1_5PT_EIGHTHS)
    set_border(borders, "insideH", size_eighths=BORDER_1PT_EIGHTHS)
    set_border(borders, "left", value="nil")
    set_border(borders, "right", value="nil")
    set_border(borders, "insideV", value="nil")


def set_cell_bottom_border(cell: etree._Element, *, size_eighths: int = BORDER_1PT_EIGHTHS) -> None:
    tcpr = cell.find("w:tcPr", namespaces=NS)
    if tcpr is None:
        tcpr = etree.Element(qn("tcPr"))
        cell.insert(0, tcpr)
    borders = tcpr.find("w:tcBorders", namespaces=NS)
    if borders is None:
        borders = etree.Element(qn("tcBorders"))
        tcpr.append(borders)
    set_border(borders, "bottom", size_eighths=size_eighths)


def set_row_header_repeat(row: etree._Element) -> None:
    trpr = row.find("w:trPr", namespaces=NS)
    if trpr is None:
        trpr = etree.Element(qn("trPr"))
        row.insert(0, trpr)
    header = trpr.find("w:tblHeader", namespaces=NS)
    if header is None:
        header = etree.Element(qn("tblHeader"))
        trpr.append(header)
    header.set(qn("val"), "true")


def set_row_cant_split(row: etree._Element, enabled: bool = False) -> None:
    trpr = row.find("w:trPr", namespaces=NS)
    if trpr is None:
        trpr = etree.Element(qn("trPr"))
        row.insert(0, trpr)
    cant = trpr.find("w:cantSplit", namespaces=NS)
    if enabled and cant is None:
        trpr.append(etree.Element(qn("cantSplit")))
    elif not enabled and cant is not None:
        trpr.remove(cant)


def set_cell_vertical_alignment(cell: etree._Element, value: str = "center") -> None:
    tcpr = cell.find("w:tcPr", namespaces=NS)
    if tcpr is None:
        tcpr = etree.Element(qn("tcPr"))
        cell.insert(0, tcpr)
    valign = tcpr.find("w:vAlign", namespaces=NS)
    if valign is None:
        valign = etree.Element(qn("vAlign"))
        tcpr.append(valign)
    valign.set(qn("val"), value)


def is_long_prose_cell(text: str) -> bool:
    clean = re.sub(r"\s+", "", text)
    if len(clean) < 18:
        return False
    return bool(re.search(r"[\u4e00-\u9fff，。；：、（）]", clean))


def normalize_tables(body: etree._Element) -> dict[str, Any]:
    changes: Counter[str] = Counter()
    table_count = 0
    skipped_front_tables = 0
    formatted_tables = 0
    continuation_review: list[dict[str, Any]] = []

    for table in body.xpath(".//w:tbl", namespaces=NS):
        table_count += 1
        text = table_text(table)
        cols = column_count(table)
        rows = len(table.xpath("./w:tr", namespaces=NS))

        # Cover/front-matter form and spacer tables are not thesis data tables.
        # Keep their WPS/template layout instead of forcing data-table rules.
        is_front_form = bool(re.search(r"作\s*者\s*姓\s*名|指\s*导\s*教\s*师|专\s*业\s*类\s*别|申\s*请\s*学\s*位", text))
        if table_count <= 3 and (not text or is_front_form):
            skipped_front_tables += 1
            continue

        formatted_tables += 1
        size = TABLE_FONT_SIZE_HALF_POINTS
        set_table_alignment(table, "center")
        set_table_borders(table)
        changes["table_borders"] += 1
        set_table_cell_margins(table, 80)
        for row_index, row in enumerate(table.xpath("./w:tr", namespaces=NS)):
            if row_index == 0:
                set_row_header_repeat(row)
                changes["table_header_repeat"] += 1
            for cell in row.xpath("./w:tc", namespaces=NS):
                if row_index == 0:
                    set_cell_bottom_border(cell, size_eighths=BORDER_1PT_EIGHTHS)
                set_cell_vertical_alignment(cell, "center")
                for paragraph in cell.xpath("./w:p", namespaces=NS):
                    cell_text = paragraph_text(paragraph)
                    if row_index > 0 and is_long_prose_cell(cell_text):
                        set_alignment(paragraph, "both")
                        changes["table_long_prose_justified"] += 1
                    else:
                        set_alignment(paragraph, "center")
                    set_indent(paragraph, first_line=0)
                    set_spacing(paragraph, line=SINGLE_LINE_SPACING, rule="auto", before=PT_3_TWIPS, after=PT_3_TWIPS)
                    run_bold = True if row_index == 0 else None
                    for run in paragraph.xpath("./w:r", namespaces=NS):
                        if set_run_font(run, east_asia="宋体", ascii_font="Times New Roman", size_half_points=size, bold=run_bold):
                            changes["table_run_font_size"] += 1
                    set_paragraph_font(paragraph, east_asia="宋体", ascii_font="Times New Roman", size_half_points=size, bold=run_bold)
        changes["formatted_tables"] += 1
        changes["tables_11pt"] += 1
        if cols >= 7:
            changes["wide_tables_layout_review"] += 1
        if cols >= 7 or rows >= 8:
            continuation_review.append({
                "table_index": table_count,
                "rows": rows,
                "columns": cols,
                "reason": "wide table" if cols >= 7 else "large table",
                "preview": text[:80],
            })

    return {
        "style_changes": changes,
        "table_count": table_count,
        "skipped_front_tables": skipped_front_tables,
        "formatted_tables": formatted_tables,
        "continuation_review": continuation_review,
    }


def write_patched_docx(source: Path, output: Path) -> dict[str, Any]:
    output.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(source, output)
    report: dict[str, Any] = {}
    footnote_changes = 0
    settings_update_fields_on_open = False

    tmp = output.with_suffix(output.suffix + ".tmp")
    with zipfile.ZipFile(output, "r") as zin, zipfile.ZipFile(tmp, "w", compression=zipfile.ZIP_DEFLATED) as zout:
        for item in zin.infolist():
            data = zin.read(item.filename)
            if item.filename == "word/document.xml":
                data, report = patch_document(data)
            elif item.filename == "word/footnotes.xml":
                data, footnote_changes = patch_footnotes(data)
            elif item.filename == "word/settings.xml":
                data, changed = update_fields_on_open(data)
                if changed:
                    settings_update_fields_on_open = True
            zout.writestr(item, data)
    tmp.replace(output)
    if footnote_changes:
        report.setdefault("style_changes", {})
        report["style_changes"]["footnotes"] = footnote_changes
    if settings_update_fields_on_open:
        report["settings_update_fields_on_open"] = True
    report["package_audit"] = audit_docx_package(output)
    risks = report["package_audit"].get("risk_findings", [])
    if risks:
        report.setdefault("unresolved", [])
        for risk in risks:
            if risk not in report["unresolved"]:
                report["unresolved"].append(risk)
    return report


def patch_footnotes(footnotes_xml: bytes) -> tuple[bytes, int]:
    root = etree.fromstring(footnotes_xml)
    changed = 0
    for footnote in root.xpath(".//w:footnote", namespaces=NS):
        footnote_type = footnote.get(qn("type"))
        if footnote_type in {"separator", "continuationSeparator"}:
            continue
        for paragraph in footnote.xpath("./w:p", namespaces=NS):
            set_alignment(paragraph, "left")
            set_indent(paragraph, first_line=0, hanging_chars=150)
            set_spacing(paragraph, line=SINGLE_LINE_SPACING, rule="auto", before=0, after=0)
            for run in paragraph.xpath("./w:r", namespaces=NS):
                set_run_font(run, east_asia="宋体", ascii_font="Times New Roman", size_half_points=SMALL_FIVE_SIZE)
            set_paragraph_font(paragraph, east_asia="宋体", ascii_font="Times New Roman", size_half_points=SMALL_FIVE_SIZE)
            changed += 1
    return etree.tostring(root, xml_declaration=True, encoding="UTF-8", standalone="yes"), changed


def audit_docx_package(docx_path: Path) -> dict[str, Any]:
    audit: dict[str, Any] = {}
    with zipfile.ZipFile(docx_path, "r") as zf:
        names = zf.namelist()
        header_files = sorted(name for name in names if re.fullmatch(r"word/header\d+\.xml", name))
        footer_files = sorted(name for name in names if re.fullmatch(r"word/footer\d+\.xml", name))
        footnote_files = sorted(name for name in names if name == "word/footnotes.xml")
        comment_files = sorted(name for name in names if name in {"word/comments.xml", "word/commentsExtended.xml"})
        document_xml = zf.read("word/document.xml")
        document_root = etree.fromstring(document_xml)
        document_text = "".join(document_root.xpath(".//w:t/text()", namespaces=NS))
        package_xml_names = [
            name for name in names
            if name == "word/document.xml"
            or re.fullmatch(r"word/header\d+\.xml", name)
            or re.fullmatch(r"word/footer\d+\.xml", name)
            or name in {"word/footnotes.xml", "word/endnotes.xml"}
        ]
        instr_text = "\n".join(xml_instr_text(zf.read(name)) for name in package_xml_names)

        audit["header_files"] = header_files
        audit["footer_files"] = footer_files
        audit["header_texts"] = [xml_text(zf.read(name))[:120] for name in header_files]
        audit["footer_texts"] = [xml_text(zf.read(name))[:120] for name in footer_files]
        audit["unique_header_texts"] = sorted(set(text for text in audit["header_texts"] if text))
        audit["unique_footer_texts"] = sorted(set(text for text in audit["footer_texts"] if text))
        audit["has_cjlu_header_text"] = any("中国计量大学硕士学位论文" in text for text in audit["header_texts"])
        audit["page_number_field_count"] = instr_text.count("PAGE")
        audit["toc_field_count"] = instr_text.count("TOC")
        audit["pageref_field_count"] = instr_text.count("PAGEREF")
        audit["seq_field_count"] = instr_text.count("SEQ")
        audit["styleref_field_count"] = instr_text.count("STYLEREF")
        audit["caption_like_figure_count"] = len(re.findall(r"图\s*\d+([.-]\d+)?\s+", document_text))
        audit["caption_like_table_count"] = len(re.findall(r"表\s*\d+([.-]\d+)?\s+", document_text))
        audit["equation_number_like_count"] = len(re.findall(r"[(（]\d+-\d+[)）]", document_text))
        audit["citation_like_count"] = len(re.findall(r"\[\d+(?:[-,，]\s*\d+)*\]", document_text))
        audit["field_error_count"] = len(re.findall(r"错误!|错误！|未定义书签|没有指定样式", document_text))
        audit["reference_type_marker_count"] = len(re.findall(r"\[(?:M|J|C|D|P|EB|R|N|A|S)(?:/OL)?\]", document_text))
        audit["unsupported_claim_count"] = len(re.findall(r"首次|领先|填补空白", document_text))
        audit["section_count"] = len(document_root.xpath(".//w:sectPr", namespaces=NS))
        audit["page_number_restart_count"] = len(document_root.xpath(".//w:pgNumType[@w:start]", namespaces=NS))
        audit["comment_file_count"] = len(comment_files)
        audit["comment_reference_count"] = len(document_root.xpath(".//w:commentReference|.//w:commentRangeStart", namespaces=NS))
        audit["content_control_count"] = len(document_root.xpath(".//w:sdt", namespaces=NS))
        audit["footnote_file_count"] = len(footnote_files)
        if footnote_files:
            footnote_root = etree.fromstring(zf.read(footnote_files[0]))
            audit["footnote_count"] = len(footnote_root.xpath(".//w:footnote[not(@w:type)]", namespaces=NS))
        else:
            audit["footnote_count"] = 0
        placeholder_patterns = [
            r"\bXXX\b",
            r"XX年XX月",
            r"专业类别名称",
            r"专业领域名称",
            r"XXXXXXXX",
        ]
        audit["placeholder_hits"] = sorted({pattern for pattern in placeholder_patterns if re.search(pattern, document_text)})
        audit["instruction_like_text_count"] = len(re.findall(r"二号字|三号字|小三号|行距|表格居中|保留原格式", document_text))
        audit["risk_findings"] = []
        if audit["caption_like_figure_count"] + audit["caption_like_table_count"] > 0 and audit["seq_field_count"] == 0:
            audit["risk_findings"].append("检测到图题/表题文本，但未检测到 SEQ 题注域；图表目录自动生成需要 WPS/人工确认。")
        if audit["has_cjlu_header_text"] and audit["styleref_field_count"] == 0:
            audit["risk_findings"].append("页眉含学校名称，但未检测到 STYLEREF 动态章标题域；右侧页眉是否随章节变化需要 WPS 确认。")
        if audit["placeholder_hits"]:
            audit["risk_findings"].append("检测到封面/前置页占位符，需要用户提供真实信息或确认保留。")
        if audit["instruction_like_text_count"]:
            audit["risk_findings"].append("检测到模板说明性文字，建议 WPS 中确认后再删除。")
        if audit["field_error_count"]:
            audit["risk_findings"].append("检测到 WPS/Word 域错误或未定义书签，需要在 WPS 中刷新目录、题注、交叉引用或修复样式。")
        if audit["comment_file_count"] or audit["comment_reference_count"]:
            audit["risk_findings"].append("检测到批注/气泡引用，是否保留或删除需要 WPS 中确认。")
    return audit


def coverage_status_lines(meta: dict[str, Any], source: Path, output: Path) -> list[str]:
    hits = meta.get("structure_hits", {})
    changes = meta.get("style_changes", {})
    tables = meta.get("table_summary", {})
    audit = meta.get("package_audit", {})
    validation = meta.get("validation", {})
    object_audit = validation.get("object_numbering_audit", {}) if validation else {}
    output_is_new = source.resolve() != output.resolve()

    def object_summary(key: str) -> str:
        item = object_audit.get(key, {}) if object_audit else {}
        if not item:
            return "验收未运行"
        return f"{item.get('count', 0)} 个；重复 {len(item.get('duplicates', []))}；缺号 {len(item.get('chapter_gaps', []))}；顺序异常 {len(item.get('order_issues', []))}"

    evidence = {
        "New output file, original unchanged": f"{'已生成新文件' if output_is_new else '输出路径与输入相同，需修正'}：{output}",
        "Chinese cover": f"{'检测到' if hits.get('cover') else '未检测到'}；占位符：{', '.join(audit.get('placeholder_hits', [])) or '未检测到'}；WPS 复核",
        "English title page": f"{'检测到' if hits.get('english_title_page') else '未检测到'}；WPS 复核",
        "Originality statement and authorization": f"{'检测到' if hits.get('originality_statement') else '未检测到'}；签名日期不自动填写",
        "Template explanatory/example text": f"模板说明性文字 {audit.get('instruction_like_text_count', 0)} 处；占位符 {len(audit.get('placeholder_hits', []))} 类；确认后删除",
        "Chinese front information page": f"{'检测到' if hits.get('front_info_page') else '未检测到'}；分类号：{'检测到' if hits.get('chinese_classification') else '未检测到'}",
        "Chinese abstract title/body": f"{'检测到并套用规则' if hits.get('chinese_abstract') else '未检测到'}；正文格式计数 {changes.get('body_run_font_size', 0)}",
        "Chinese keywords/classification": f"关键词 {'检测到' if hits.get('chinese_keywords') else '未检测到'}；分类号 {'检测到' if hits.get('chinese_classification') else '未检测到'}；处理 {changes.get('keyword_cn', 0)}",
        "English abstract title/body": f"{'检测到并套用规则' if hits.get('english_abstract') else '未检测到'}",
        "English keywords/classification": f"Keywords {'检测到' if hits.get('english_keywords') else '未检测到'}；Classification {'检测到' if hits.get('english_classification') else '未检测到'}；处理 {changes.get('keyword_en', 0)}",
        "Table of contents": f"{'检测到' if hits.get('contents') else '未检测到'}；TOC 域 {audit.get('toc_field_count', 0)}；PAGEREF 域 {audit.get('pageref_field_count', 0)}；需 WPS 刷新",
        "Unresolved fields and bookmarks": f"域错误/未定义书签 {audit.get('field_error_count', 0)} 处；WPS 刷新或修复样式",
        "Figure/table list": f"{'检测到' if hits.get('figure_table_list') else '未检测到'}；SEQ 域 {audit.get('seq_field_count', 0)}；需 WPS 生成/刷新",
        "Symbols and abbreviations list": "检测到并处理" if hits.get("symbols_abbrev") else "未检测到，按不适用或需用户补充处理",
        "Chapter headings": f"处理 {changes.get('heading1_direct_format', 0)} 处",
        "First-level section headings": f"处理 {changes.get('heading2_direct_format', 0)} 处",
        "Second-level section headings": f"处理 {changes.get('heading3_direct_format', 0)} 处",
        "In-section headings": f"处理 {changes.get('inline_heading', 0)} 处",
        "Body paragraphs": f"处理 {changes.get('body_run_font_size', 0)} 段",
        "Figure captions": f"处理 {changes.get('figure_caption_direct_format', 0)} 处；图题文本 {audit.get('caption_like_figure_count', 0)}",
        "Figure numbering consistency": object_summary("figures"),
        "Figure placement and relationship to text": "按模板纳入报告审计：图随文后、图表不重复、题注/图体同页、续图候选需 WPS 复核",
        "Figure notes": f"注释处理总数 {changes.get('note_direct_format', 0)}；图注/表注需按上下文 WPS 抽查",
        "Text inside figures": "仅审计和 WPS 复核；不自动编辑图片/矢量内部文字",
        "Map and figure compliance": "地图合规、图中文字可读性、术语/符号/单位一致性为用户/WPS 复核项",
        "Table captions": f"处理 {changes.get('table_caption_direct_format', 0)} 处；表题文本 {audit.get('caption_like_table_count', 0)}",
        "Table numbering consistency": object_summary("tables"),
        "Table placement and relationship to text": f"按模板纳入报告审计：表随文后、图表不重复、续表候选 {len(tables.get('continuation_review', []))} 个",
        "Table body text": f"数据表 {tables.get('formatted_tables', 0)} 个；表内字体/字号处理 {changes.get('table_run_font_size', 0)} 处",
        "Table semantic structure": "三线表适用性、表头横读、数据竖读、量/单位格式和统计符号为审计项，不自动改写数据",
        "Table borders": f"处理 {changes.get('table_borders', 0)} 个数据表；上/下 1.5 磅，内部横线 1 磅",
        "Table notes": f"注释处理总数 {changes.get('note_direct_format', 0)}；表注需 WPS 抽查",
        "Continuation table repeat header": f"设置 {changes.get('table_header_repeat', 0)} 个表格首行重复；候选复核 {len(tables.get('continuation_review', []))} 个",
        "Explicit continuation label `续`": "未自动插入；等待 WPS 分页确认后再处理",
        "Displayed equations": f"处理 {changes.get('equation_paragraph', 0)} 处；疑似编号 {audit.get('equation_number_like_count', 0)} 个",
        "Equation numbering": f"疑似编号 {audit.get('equation_number_like_count', 0)} 个；右端对齐需 WPS 复核",
        "Equation numbering consistency": object_summary("equations"),
        "Footnotes": f"脚注 {audit.get('footnote_count', 0)} 个；处理 {changes.get('footnotes', 0)} 处",
        "In-text citation markers": f"疑似引用标记 {audit.get('citation_like_count', 0)} 个；已自动处理上标 {changes.get('citation_superscript', 0)} 组；顺序需审计",
        "Reference heading": f"{'检测到' if hits.get('references') else '未检测到'}；标题按前后置标题规则处理",
        "Reference entries": f"处理 {changes.get('reference_entry', 0)} 条",
        "Reference type-specific examples": f"参考文献类型标识 {audit.get('reference_type_marker_count', 0)} 个；按 GB/T 7714 类型示例审计",
        "Reference order and GB/T 7714 punctuation": "仅审计，不自动改写参考文献内容",
        "Appendices": f"{'检测到并处理' if hits.get('appendix') else '未检测到；可不适用或需用户补充'}",
        "Conclusion or concluding remarks": f"{'检测到并处理' if hits.get('conclusion') else '未检测到'}；疑似高风险表述 {audit.get('unsupported_claim_count', 0)} 处需用户确认",
        "Acknowledgements": f"{'检测到并处理' if hits.get('acknowledgements') else '未检测到'}",
        "Acknowledgements one-page limit": "WPS 分页确认项；自动报告中标记致谢页但不依据非 WPS 分页下结论",
        "Author biography": f"{'检测到并处理' if hits.get('author_bio') else '未检测到；模板包含该页，需确认提交要求'}",
        "Author biography required facts": "出生年月、学位经历、学术成果、科研项目、获奖情况为用户内容项，只审计不编造",
        "Headers/footers": f"页眉 {len(audit.get('header_files', []))} 个，页脚 {len(audit.get('footer_files', []))} 个；学校页眉 {'有' if audit.get('has_cjlu_header_text') else '无'}；STYLEREF {audit.get('styleref_field_count', 0)}；需 WPS 复核",
        "Page-number restarts": f"PAGE 域 {audit.get('page_number_field_count', 0)}；页码重启 {audit.get('page_number_restart_count', 0)}；需 WPS 复核",
        "PDF export": "未执行；按用户要求仅在明确要求时由 WPS 导出",
    }

    lines = []
    for area, coverage in COVERAGE_ROWS:
        lines.append(f"| {area} | {coverage} | {evidence.get(area, '已纳入报告检查')} |")
    return lines


def markdown_report(source: Path, output: Path, template_doc: Path, template_pdf: Path, meta: dict[str, Any]) -> str:
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    skill_root = Path(__file__).resolve().parents[1]
    spec_path = skill_root / "references" / "template-format-spec.md"
    coverage_path = skill_root / "references" / "coverage-matrix.md"
    hits = meta.get("structure_hits", {})
    style_changes = meta.get("style_changes", {})
    table_summary = meta.get("table_summary", {})
    package_audit = meta.get("package_audit", {})
    validation = meta.get("validation", {})
    reference_audit = validation.get("reference_citation_audit", {}) if validation else {}
    reference_type_audit = validation.get("reference_type_audit", {}) if validation else {}
    object_audit = validation.get("object_numbering_audit", {}) if validation else {}
    footnote_audit = validation.get("footnote_audit", {}) if validation else {}
    required_content = validation.get("required_content_audit", {}) if validation else {}
    front_matter = validation.get("front_matter_audit", {}) if validation else {}
    appendix_audit = validation.get("appendix_numbering_audit", {}) if validation else {}
    heading_audit = validation.get("heading_numbering_audit", {}) if validation else {}
    field_page_audit = validation.get("field_page_audit", {}) if validation else {}
    equation_reference_audit = validation.get("equation_reference_audit", {}) if validation else {}
    continuation_review = table_summary.get("continuation_review", [])
    unresolved = meta.get("unresolved", [])
    lines = [
        "# 中国计量大学硕士论文模板格式处理报告",
        "",
        f"- 生成时间：{now}",
        f"- 输入原稿：`{source}`",
        f"- 输出 DOCX：`{output}`",
        f"- 模板 DOC：`{template_doc}`",
        f"- 模板 PDF：`{template_pdf}`",
        f"- 完整格式规格：`{spec_path}`",
        f"- 覆盖矩阵：`{coverage_path}`",
        "- 默认策略：原稿副本套格式，不覆盖原稿",
        "- 视觉标准：最终以 WPS 打开后的呈现为准",
        "",
        "## 自动处理内容",
        "",
        f"- 正文段落套用 `正文段落` 样式：{style_changes.get('body', 0)} 处",
        f"- 一级标题样式变更：{style_changes.get('heading1', 0)} 处；直接格式规范：{style_changes.get('heading1_direct_format', 0)} 处",
        f"- 二级标题样式变更：{style_changes.get('heading2', 0)} 处；直接格式规范：{style_changes.get('heading2_direct_format', 0)} 处",
        f"- 三级标题样式变更：{style_changes.get('heading3', 0)} 处；直接格式规范：{style_changes.get('heading3_direct_format', 0)} 处",
        f"- 前置/后置标题格式规范：{style_changes.get('front_post_title_format', 0)} 处",
        f"- 关键词/分类号格式规范：{style_changes.get('keyword_cn', 0) + style_changes.get('keyword_en', 0)} 处",
        f"- 节内标题格式规范：{style_changes.get('inline_heading', 0)} 处",
        f"- 图题/表题直接格式规范：{style_changes.get('caption_direct_format', 0)} 处",
        f"- 其中图题规范：{style_changes.get('figure_caption_direct_format', 0)} 处",
        f"- 其中表题规范：{style_changes.get('table_caption_direct_format', 0)} 处",
        f"- 图表注释直接格式规范：{style_changes.get('note_direct_format', 0)} 处",
        f"- 参考文献条目基础格式规范：{style_changes.get('reference_entry', 0)} 处",
        f"- 可识别公式段落规范：{style_changes.get('equation_paragraph', 0)} 处",
        f"- 脚注格式规范：{style_changes.get('footnotes', 0)} 处",
        f"- 文内引用标记上标规范：{style_changes.get('citation_superscript', 0)} 组",
        f"- 正文已有文字字体/字号规范：{style_changes.get('body_run_font_size', 0)} 段",
        f"- 表格数据表规范：{style_changes.get('formatted_tables', 0)} 个",
        f"- 表格内文字字体/字号规范：{style_changes.get('table_run_font_size', 0)} 处",
        f"- 表格统一设置为 11 pt 宋体/Times New Roman：{style_changes.get('tables_11pt', 0)} 个",
        f"- 表格边线设置：上/下边线 1.5 磅，第二条线和辅助线 1 磅：{style_changes.get('table_borders', 0)} 个",
        f"- 表格长文本单元格两端对齐：{style_changes.get('table_long_prose_justified', 0)} 段",
        f"- 宽表保留 11 pt 并标记 WPS 版面复核：{style_changes.get('wide_tables_layout_review', 0)} 个",
        f"- 设置跨页重复表头：{style_changes.get('table_header_repeat', 0)} 个表格",
        f"- 删除段落级自动编号属性以避免 WPS 重复编号：{style_changes.get('removed_heading_numbering', 0)} 处",
        f"- 标记 WPS 打开时更新域：{'是' if meta.get('settings_update_fields_on_open') else '否/已存在'}",
        "",
        "## 自动验收状态",
        "",
        f"- 验收结果：{validation.get('status', '未运行')}",
        f"- 自动验收失败项：{len(validation.get('failures', [])) if validation else '未运行'}",
        f"- 自动验收警告项：{len(validation.get('warnings', [])) if validation else '未运行'}",
        f"- 内容长度变化：{validation.get('content_length', {}).get('delta', '未运行') if validation else '未运行'}",
        f"- 页面尺寸集合：{validation.get('page_layout', {}).get('unique_page_sizes', '未运行') if validation else '未运行'}",
        f"- 页边距集合：{validation.get('page_layout', {}).get('unique_margins', '未运行') if validation else '未运行'}",
        f"- 目录域数量：{field_page_audit.get('toc_fields', '未运行')}；交叉页码域数量：{field_page_audit.get('pageref_fields', '未运行')}",
        f"- 题注 SEQ 域数量：{field_page_audit.get('seq_fields', '未运行')}；页眉 STYLEREF 域数量：{field_page_audit.get('styleref_fields', '未运行')}",
        f"- PAGE 页码域数量：{field_page_audit.get('page_fields', '未运行')}；域错误数量：{field_page_audit.get('field_error_count', '未运行')}",
        f"- 前置罗马页码设置：{field_page_audit.get('has_roman_front_numbering', '未运行')}；正文页码从 1 重启：{field_page_audit.get('has_main_number_restart', '未运行')}",
        f"- 封面/前置页字段缺失：{front_matter.get('missing_fields', '未运行')}",
        f"- 封面/前置页占位内容：{front_matter.get('placeholder_hits', '未运行')}",
        f"- 中文关键词数量：{required_content.get('chinese_keywords', {}).get('count', '未运行')}",
        f"- 英文关键词数量：{required_content.get('english_keywords', {}).get('count', '未运行')}",
        f"- 中文分类号内容存在：{required_content.get('classification', {}).get('chinese_present', '未运行')}",
        f"- 中文分类号数量：{required_content.get('classification', {}).get('chinese_count', '未运行')}",
        f"- 英文 Classification 内容存在：{required_content.get('classification', {}).get('english_present', '未运行')}",
        f"- 研究方向汉字数：{front_matter.get('research_direction_cjk_count', '未运行')}；不超过 12 字：{front_matter.get('research_direction_length_ok', '未运行')}",
        f"- 章编号顺序正确：{heading_audit.get('chapter_sequence_ok', '未运行')}；缺章 {heading_audit.get('missing_chapters', '未运行')}",
        f"- 小节编号末位带点样本：{len(heading_audit.get('trailing_dot_samples', [])) if heading_audit else '未运行'}",
        f"- 四级或更深标题样本：{len(heading_audit.get('too_deep_samples', [])) if heading_audit else '未运行'}",
        f"- 脚注格式审计：{footnote_audit.get('count', '未运行')} 条；失败 {len(footnote_audit.get('failures', [])) if footnote_audit else '未运行'} 项",
        f"- 脚注按页重启设置：{footnote_audit.get('restart_by_page_detected', '未运行')}；numRestart={footnote_audit.get('num_restart_values', '未运行')}",
        f"- 参考文献编号连续：{reference_audit.get('reference_numbers_consecutive', '未运行')}",
        f"- 文内引用组数量：{reference_audit.get('citation_group_count', '未运行')}",
        f"- 文内引用越界数量：{len(reference_audit.get('out_of_range_citations', [])) if reference_audit else '未运行'}",
        f"- 引用首次出现顺序疑点：{len(reference_audit.get('first_seen_inversions', [])) if reference_audit else '未运行'}",
        f"- 引用组中文逗号样本：{len(reference_audit.get('chinese_comma_citation_samples', [])) if reference_audit else '未运行'}",
        f"- 引用置于标点后样本：{len(reference_audit.get('citation_after_punctuation_samples', [])) if reference_audit else '未运行'}",
        f"- 参考文献类型分布：{reference_type_audit.get('type_counts', '未运行')}",
        f"- 缺少参考文献类型标志样本：{len(reference_type_audit.get('missing_type_samples', [])) if reference_type_audit else '未运行'}",
        f"- 附录编号顺序：{appendix_audit.get('appendix_labels', '未运行')}；顺序正确 {appendix_audit.get('sequence_ok', '未运行')}",
        f"- 附录内图表公式编号样本：{appendix_audit.get('appendix_object_labels', '未运行')}",
        f"- 图编号审计：{object_audit.get('figures', {}).get('count', '未运行')} 个；重复 {len(object_audit.get('figures', {}).get('duplicates', [])) if object_audit else '未运行'}；缺号 {len(object_audit.get('figures', {}).get('chapter_gaps', [])) if object_audit else '未运行'}",
        f"- 表编号审计：{object_audit.get('tables', {}).get('count', '未运行')} 个；重复 {len(object_audit.get('tables', {}).get('duplicates', [])) if object_audit else '未运行'}；缺号 {len(object_audit.get('tables', {}).get('chapter_gaps', [])) if object_audit else '未运行'}",
        f"- 公式编号审计：{object_audit.get('equations', {}).get('count', '未运行')} 个；重复 {len(object_audit.get('equations', {}).get('duplicates', [])) if object_audit else '未运行'}；缺号 {len(object_audit.get('equations', {}).get('chapter_gaps', [])) if object_audit else '未运行'}",
        f"- 公式引用审计：引用 {equation_reference_audit.get('reference_count', '未运行')} 处；缺失公式编号 {len(equation_reference_audit.get('missing_equation_labels', [])) if equation_reference_audit else '未运行'}；格式疑点 {len(equation_reference_audit.get('malformed_reference_samples', [])) if equation_reference_audit else '未运行'}",
    ]
    for item in validation.get("failures", [])[:20] if validation else []:
        lines.append(f"- 失败：{item}")
    for item in validation.get("warnings", [])[:20] if validation else []:
        lines.append(f"- 警告：{item}")
    lines.extend([
        "",
        "## 结构检查",
        "",
    ])
    labels = {
        "cover": "封面",
        "english_title_page": "英文题名页",
        "front_info_page": "中文前置信息页",
        "originality_statement": "原创性声明/授权页",
        "chinese_abstract": "中文摘要",
        "chinese_keywords": "中文关键词",
        "chinese_classification": "中文分类号",
        "english_abstract": "英文摘要",
        "english_keywords": "英文关键词",
        "english_classification": "英文分类号",
        "contents": "目录",
        "figure_table_list": "图和附表清单",
        "symbols_abbrev": "符号和缩略语说明",
        "chapter_one": "正文第 1 章",
        "references": "参考文献",
        "acknowledgements": "致谢",
        "appendix": "附录",
        "author_bio": "作者简历",
    }
    for key, label in labels.items():
        lines.append(f"- {label}：{'检测到' if hits.get(key) else '未检测到'}")
    lines.extend([
        "",
        "## WPS 终检状态",
        "",
        "- 当前报告由程序生成；需要在 WPS 中打开输出 DOCX 做最终视觉确认。",
        "- 目录刷新、页眉页码、PDF 导出均应以 WPS 为准。",
        "- 页眉页脚、页码重启、图表目录、续表显式标签、封面/前置页字段和 PDF 导出属于 WPS 终检或用户内容确认项，不能仅凭程序处理宣称完成。",
        "",
        "## 覆盖矩阵摘要",
        "",
        "- 已自动处理：正文段落、标题层级、前置/后置标题、关键词/分类号、图题/表题、图表注、可识别公式段落、脚注、参考文献条目、正文数据表字体/字号/边线/对齐/重复表头。",
        "- 已审计/报告：封面、原创性声明/授权页、摘要、目录、正文第 1 章、参考文献、致谢、附录、模板说明文字残留、宽表/大表续表复核项。",
        "- 需要 WPS 确认：目录刷新、页眉页脚、页码重启、图表目录生成、续表显式 `续` 标签、PDF 导出。",
        "- 需要用户内容：缺失的真实封面字段、签名日期、分类号、附录、作者简历、以及任何真实学术内容。",
        "",
        "## 覆盖矩阵逐项证据",
        "",
        "| 模板区域 | 覆盖方式 | 本次证据/状态 |",
        "| --- | --- | --- |",
    ])
    lines.extend(coverage_status_lines(meta, source, output))
    lines.extend([
        "",
        "## 包级审计",
        "",
        f"- 页眉文件数：{len(package_audit.get('header_files', []))}",
        f"- 页脚文件数：{len(package_audit.get('footer_files', []))}",
        f"- 页眉含 `中国计量大学硕士学位论文`：{'是' if package_audit.get('has_cjlu_header_text') else '否/未检测到'}",
        f"- 不同页眉文本数量：{len(package_audit.get('unique_header_texts', []))}",
        f"- 不同页脚文本数量：{len(package_audit.get('unique_footer_texts', []))}",
        f"- PAGE 域数量：{package_audit.get('page_number_field_count', 0)}",
        f"- TOC 域数量：{package_audit.get('toc_field_count', 0)}",
        f"- PAGEREF 域数量：{package_audit.get('pageref_field_count', 0)}",
        f"- SEQ 域数量：{package_audit.get('seq_field_count', 0)}",
        f"- STYLEREF 域数量：{package_audit.get('styleref_field_count', 0)}",
        f"- 疑似图题文本数量：{package_audit.get('caption_like_figure_count', 0)}",
        f"- 疑似表题文本数量：{package_audit.get('caption_like_table_count', 0)}",
        f"- 疑似公式编号数量：{package_audit.get('equation_number_like_count', 0)}",
        f"- 验收识别图题数量：{object_audit.get('figures', {}).get('count', '未运行') if object_audit else '未运行'}",
        f"- 验收识别表题数量：{object_audit.get('tables', {}).get('count', '未运行') if object_audit else '未运行'}",
        f"- 验收识别独立公式编号数量：{object_audit.get('equations', {}).get('count', '未运行') if object_audit else '未运行'}",
        f"- 疑似文内引用标记数量：{package_audit.get('citation_like_count', 0)}",
        f"- 验收识别文内引用组数量：{reference_audit.get('citation_group_count', '未运行')}",
        f"- 验收识别参考文献条目数量：{reference_audit.get('reference_entry_count', '未运行')}",
        f"- 参考文献编号范围：{reference_audit.get('reference_numbers_min', '未运行')} - {reference_audit.get('reference_numbers_max', '未运行')}",
        f"- 未被文内引用的参考文献编号数量：{len(reference_audit.get('uncited_reference_numbers', [])) if reference_audit else '未运行'}",
        f"- 文档节数量：{package_audit.get('section_count', 0)}",
        f"- 页码重启设置数量：{package_audit.get('page_number_restart_count', 0)}",
        f"- 批注文件数：{package_audit.get('comment_file_count', 0)}；批注引用数量：{package_audit.get('comment_reference_count', 0)}",
        f"- 内容控件数量：{package_audit.get('content_control_count', 0)}",
        f"- 脚注文件数：{package_audit.get('footnote_file_count', 0)}；脚注数量：{package_audit.get('footnote_count', 0)}",
        f"- 封面/前置占位符命中：{', '.join(package_audit.get('placeholder_hits', [])) if package_audit.get('placeholder_hits') else '未检测到'}",
        f"- 模板说明性文字命中数量：{package_audit.get('instruction_like_text_count', 0)}",
    ])
    if package_audit.get("risk_findings"):
        lines.append("- 包级风险提示：")
        lines.extend(f"  - {item}" for item in package_audit.get("risk_findings", []))
    lines.extend([
        "",
        "## 表格与续表检查",
        "",
        f"- 表格总数：{table_summary.get('table_count', 0)}",
        f"- 跳过封面/前置表单表格：{table_summary.get('skipped_front_tables', 0)}",
        f"- 已格式化数据表格：{table_summary.get('formatted_tables', 0)}",
        f"- 需要 WPS 续表/跨页复核的宽表或大表：{len(continuation_review)}",
    ])
    for item in continuation_review[:30]:
        lines.append(f"- 表 {item.get('table_index')}：{item.get('rows')} 行 x {item.get('columns')} 列，{item.get('reason')}，预览：{item.get('preview')}")
    if len(continuation_review) > 30:
        lines.append(f"- 另有 {len(continuation_review) - 30} 个表格未在报告中展开。")
    lines.extend([
        "",
        "说明：脚本已设置首行跨页重复表头；显式 `续表` 字样必须等 WPS 分页确认后再添加，避免错标或改变分页。",
        "",
        "## 需要确认或后续处理",
        "",
    ])
    if unresolved:
        lines.extend(f"- {item}" for item in unresolved)
    else:
        lines.append("- 暂未发现必须人工确认的结构项。")
    lines.extend([
        "",
        "## 标题样本",
        "",
    ])
    for sample in meta.get("heading_samples", []):
        lines.append(f"- {sample}")
    lines.append("")
    return "\n".join(lines)


def main() -> int:
    parser = argparse.ArgumentParser(description="Format a CJLU master's thesis DOCX using the source-copy route.")
    parser.add_argument("source", type=Path, help="Input WPS .docx draft")
    parser.add_argument("--output-dir", type=Path, help="Output directory. Default: 排版输出 beside the input DOCX.")
    parser.add_argument("--stamp", default=datetime.now().strftime("%Y%m%d_%H%M%S"))
    parser.add_argument("--template-doc", type=Path, default=Path(__file__).resolve().parents[1] / "assets" / "硕士学位论文模板.doc")
    parser.add_argument("--template-pdf", type=Path, default=Path(__file__).resolve().parents[1] / "assets" / "硕士学位论文模板.pdf")
    args = parser.parse_args()

    if args.source.suffix.lower() != ".docx":
        raise SystemExit("Only .docx input is supported by this script.")
    if not args.source.exists():
        raise SystemExit(f"Input not found: {args.source}")

    output_dir = args.output_dir or (args.source.parent / "排版输出")
    stem = args.source.stem
    out_docx = output_dir / f"{stem}_排版版_{args.stamp}.docx"
    out_md = output_dir / f"{stem}_格式报告_{args.stamp}.md"
    out_json = output_dir / f"{stem}_格式报告_{args.stamp}.json"
    out_validation_json = output_dir / f"{stem}_验收报告_{args.stamp}.json"
    out_wps_checklist = output_dir / f"{stem}_WPS终检清单_{args.stamp}.md"

    meta = write_patched_docx(args.source, out_docx)
    if validate_docx is not None:
        try:
            validation = validate_docx(out_docx, args.source)
            meta["validation"] = validation
            out_validation_json.write_text(json.dumps(validation, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        except Exception as exc:  # pragma: no cover - keep formatting output available
            meta["validation"] = {"status": "error", "error": str(exc)}
    out_md.write_text(markdown_report(args.source, out_docx, args.template_doc, args.template_pdf, meta), encoding="utf-8")
    out_json.write_text(json.dumps(meta, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    if make_checklist is not None and meta.get("validation"):
        checklist = make_checklist(docx_path=out_docx, validation=meta.get("validation", {}), formatting=meta, output_path=out_wps_checklist)
        out_wps_checklist.write_text(checklist, encoding="utf-8")
    print(json.dumps({
        "output_docx": str(out_docx),
        "report_md": str(out_md),
        "report_json": str(out_json),
        "validation_json": str(out_validation_json) if out_validation_json.exists() else None,
        "wps_checklist": str(out_wps_checklist) if out_wps_checklist.exists() else None,
        "validation_status": meta.get("validation", {}).get("status"),
    }, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
