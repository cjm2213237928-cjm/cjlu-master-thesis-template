#!/usr/bin/env python3
"""Validate key CJLU thesis formatting rules in a generated DOCX."""

from __future__ import annotations

import argparse
import json
import re
import zipfile
from collections import Counter
from pathlib import Path
from typing import Any

from lxml import etree

W = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"
M = "http://schemas.openxmlformats.org/officeDocument/2006/math"
NS = {"w": W, "m": M}

STYLE_BODY = "16"
SMALL_FOUR_SIZE = "24"
SMALL_FIVE_SIZE = "18"
TABLE_FONT_SIZE = "22"
FIVE_SIZE = "21"
THREE_SIZE = "32"
FOUR_SIZE = "28"
THIRTEEN_PT_SIZE = "26"
LINE_SINGLE = "240"
LINE_16PT = "320"
LINE_20PT = "400"
PT_3 = "60"
PT_6 = "120"
PT_12 = "240"
PT_18 = "360"
PT_24 = "480"
A4_PGSZ = ("11906", "16838")
DEFAULT_MARGINS = {
    "top": "1701",
    "right": "1701",
    "bottom": "1701",
    "left": "1701",
    "header": "1247",
    "footer": "1247",
    "gutter": "0",
}


def qn(tag: str) -> str:
    return f"{{{W}}}{tag}"


def parse_xml(zf: zipfile.ZipFile, name: str) -> etree._Element:
    return etree.fromstring(zf.read(name))


def paragraph_text(paragraph: etree._Element) -> str:
    return "".join(paragraph.xpath(".//w:t/text()", namespaces=NS)).strip()


def xml_text(xml_bytes: bytes) -> str:
    root = etree.fromstring(xml_bytes)
    return "".join(root.xpath(".//w:t/text()", namespaces=NS))


def xml_instr_text(xml_bytes: bytes) -> str:
    root = etree.fromstring(xml_bytes)
    values = root.xpath(".//w:instrText/text()", namespaces=NS)
    values.extend(root.xpath(".//w:fldSimple/@w:instr", namespaces=NS))
    return "\n".join(values)


def p_style(paragraph: etree._Element) -> str | None:
    node = paragraph.find("w:pPr/w:pStyle", namespaces=NS)
    return node.get(qn("val")) if node is not None else None


def p_value(paragraph: etree._Element, path: str, attr: str = "val") -> str | None:
    node = paragraph.find(path, namespaces=NS)
    return node.get(qn(attr)) if node is not None else None


def run_props(run: etree._Element) -> dict[str, str | None]:
    fonts = run.find("w:rPr/w:rFonts", namespaces=NS)
    bold = run.find("w:rPr/w:b", namespaces=NS)
    return {
        "eastAsia": fonts.get(qn("eastAsia")) if fonts is not None else None,
        "ascii": fonts.get(qn("ascii")) if fonts is not None else None,
        "hAnsi": fonts.get(qn("hAnsi")) if fonts is not None else None,
        "size": p_value(run, "w:rPr/w:sz"),
        "bold": "true" if bold is not None and bold.get(qn("val"), "1") not in {"0", "false"} else None,
    }


def paragraph_run_failures(
    paragraph: etree._Element,
    *,
    size: str,
    east_asia: str,
    ascii_font: str,
) -> list[str]:
    failures: list[str] = []
    for run in paragraph.xpath("./w:r[.//w:t]", namespaces=NS):
        props = run_props(run)
        if props["size"] != size:
            failures.append(f"字号 {props['size']} != {size}")
        if props["eastAsia"] != east_asia:
            failures.append(f"中文字体 {props['eastAsia']} != {east_asia}")
        if props["ascii"] != ascii_font:
            failures.append(f"西文字体 {props['ascii']} != {ascii_font}")
        if failures:
            break
    return failures


def check_paragraph(
    paragraph: etree._Element,
    *,
    text: str,
    kind: str,
    expected: dict[str, str],
) -> list[dict[str, str]]:
    issues: list[dict[str, str]] = []
    actuals = {
        "alignment": p_value(paragraph, "w:pPr/w:jc"),
        "line": p_value(paragraph, "w:pPr/w:spacing", "line"),
        "lineRule": p_value(paragraph, "w:pPr/w:spacing", "lineRule"),
        "before": p_value(paragraph, "w:pPr/w:spacing", "before"),
        "after": p_value(paragraph, "w:pPr/w:spacing", "after"),
        "firstLineChars": p_value(paragraph, "w:pPr/w:ind", "firstLineChars"),
        "firstLine": p_value(paragraph, "w:pPr/w:ind", "firstLine"),
        "hangingChars": p_value(paragraph, "w:pPr/w:ind", "hangingChars"),
    }
    for key, value in expected.items():
        if key in {"size", "eastAsia", "ascii"}:
            continue
        if actuals.get(key) != value:
            issues.append({"kind": kind, "text": text[:80], "field": key, "actual": str(actuals.get(key)), "expected": value})
    if all(key in expected for key in ["size", "eastAsia", "ascii"]):
        font_issues = paragraph_run_failures(
            paragraph,
            size=expected["size"],
            east_asia=expected["eastAsia"],
            ascii_font=expected["ascii"],
        )
        for issue in font_issues:
            issues.append({"kind": kind, "text": text[:80], "field": "run_font", "actual": issue, "expected": "template font/size"})
    return issues


def check_keyword_runs(paragraph: etree._Element, *, text: str, english: bool) -> list[dict[str, str]]:
    issues: list[dict[str, str]] = []
    runs = paragraph.xpath("./w:r[.//w:t]", namespaces=NS)
    if not runs:
        return [{"kind": "keyword_en" if english else "keyword_cn", "text": text[:80], "field": "keyword_runs", "actual": "missing", "expected": "label/value runs"}]
    expected = []
    if english:
        expected = [("Times New Roman", "Times New Roman", SMALL_FOUR_SIZE)] * len(runs)
    else:
        expected = [("黑体", "Times New Roman", SMALL_FOUR_SIZE)] + [("宋体", "Times New Roman", SMALL_FOUR_SIZE)] * (len(runs) - 1)
    for run, (east_asia, ascii_font, size) in zip(runs, expected):
        props = run_props(run)
        if props["eastAsia"] != east_asia or props["ascii"] != ascii_font or props["size"] != size:
            issues.append({
                "kind": "keyword_en" if english else "keyword_cn",
                "text": text[:80],
                "field": "keyword_run_font",
                "actual": str(props),
                "expected": f"{size} half-points {east_asia}/{ascii_font}",
            })
            break
    return issues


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
    if re.match(r"[图表]\s*\d+([.-]\d+)?\s+", clean) and len(clean) <= 90:
        return "caption"
    if re.match(r"注[:：]", clean):
        return "note"
    if zone == "references":
        return "reference_entry"
    if zone in {"main", "acknowledgements", "appendix", "author_bio", "front_body"}:
        return "body"
    return "other"


def table_text(table: etree._Element) -> str:
    return "".join(table.xpath(".//w:t/text()", namespaces=NS)).strip()


def column_count(table: etree._Element) -> int:
    counts = []
    for row in table.xpath("./w:tr", namespaces=NS):
        total = 0
        for cell in row.xpath("./w:tc", namespaces=NS):
            span = cell.find("w:tcPr/w:gridSpan", namespaces=NS)
            total += int(span.get(qn("val"))) if span is not None and span.get(qn("val")) else 1
        if total:
            counts.append(total)
    return max(counts) if counts else 0


def is_front_form_table(index: int, text: str) -> bool:
    form_like = bool(re.search(r"作\s*者\s*姓\s*名|指\s*导\s*教\s*师|专\s*业\s*类\s*别|申\s*请\s*学\s*位", text))
    return index <= 3 and (not text or form_like)


def validate_tables(body: etree._Element) -> tuple[Counter[str], list[dict[str, Any]], list[dict[str, Any]]]:
    counts: Counter[str] = Counter()
    failures: list[dict[str, Any]] = []
    continuation: list[dict[str, Any]] = []
    for table_index, table in enumerate(body.xpath(".//w:tbl", namespaces=NS), start=1):
        text = table_text(table)
        if is_front_form_table(table_index, text):
            counts["skipped_front_tables"] += 1
            continue
        counts["data_tables"] += 1
        borders = table.find("w:tblPr/w:tblBorders", namespaces=NS)
        border_expected = {"top": "12", "bottom": "12", "insideH": "8"}
        for name, expected_size in border_expected.items():
            node = borders.find(f"w:{name}", namespaces=NS) if borders is not None else None
            actual = node.get(qn("sz")) if node is not None else None
            val = node.get(qn("val")) if node is not None else None
            if actual != expected_size or val != "single":
                failures.append({"table": table_index, "field": f"border_{name}", "actual": f"{val}/{actual}", "expected": f"single/{expected_size}"})
        for name in ["left", "right", "insideV"]:
            node = borders.find(f"w:{name}", namespaces=NS) if borders is not None else None
            actual = node.get(qn("val")) if node is not None else None
            if actual != "nil":
                failures.append({"table": table_index, "field": f"border_{name}", "actual": str(actual), "expected": "nil"})
        rows = table.xpath("./w:tr", namespaces=NS)
        cols = column_count(table)
        if rows:
            header = rows[0].find("w:trPr/w:tblHeader", namespaces=NS)
            if header is None:
                failures.append({"table": table_index, "field": "repeat_header", "actual": "missing", "expected": "true"})
        if cols >= 7 or len(rows) >= 8:
            continuation.append({"table": table_index, "rows": len(rows), "columns": cols, "preview": text[:80]})
        for row_index, row in enumerate(rows):
            for cell in row.xpath("./w:tc", namespaces=NS):
                valign = cell.find("w:tcPr/w:vAlign", namespaces=NS)
                if valign is None or valign.get(qn("val")) != "center":
                    failures.append({"table": table_index, "field": "vertical_alignment", "actual": valign.get(qn("val")) if valign is not None else None, "expected": "center"})
                    break
                for paragraph in cell.xpath("./w:p", namespaces=NS):
                    alignment = p_value(paragraph, "w:pPr/w:jc")
                    if alignment not in {"center", "both"}:
                        failures.append({"table": table_index, "field": "cell_horizontal_alignment", "actual": str(alignment), "expected": "center or justified"})
                        break
                    spacing = paragraph.find("w:pPr/w:spacing", namespaces=NS)
                    if spacing is None or spacing.get(qn("before")) != PT_3 or spacing.get(qn("after")) != PT_3 or spacing.get(qn("line")) != LINE_SINGLE:
                        failures.append({"table": table_index, "field": "cell_spacing", "actual": etree.tostring(spacing, encoding="unicode") if spacing is not None else None, "expected": "before 3pt, after 3pt, single"})
                        break
                    for run in paragraph.xpath("./w:r[.//w:t]", namespaces=NS):
                        props = run_props(run)
                        if props["size"] != TABLE_FONT_SIZE or props["eastAsia"] != "宋体" or props["ascii"] != "Times New Roman":
                            failures.append({"table": table_index, "field": "cell_font", "actual": props, "expected": "11pt 宋体/Times New Roman"})
                            break
                        if row_index == 0 and props["bold"] != "true":
                            failures.append({"table": table_index, "field": "header_bold", "actual": props, "expected": "bold header row"})
                            break
                    if failures and failures[-1].get("table") == table_index and failures[-1].get("field") in {"cell_horizontal_alignment", "cell_spacing", "cell_font", "header_bold"}:
                        break
    return counts, failures, continuation


def audit_footnotes(zf: zipfile.ZipFile, names: list[str]) -> dict[str, Any]:
    if "word/footnotes.xml" not in names:
        return {"count": 0, "failures": [], "restart_by_page_detected": False, "num_restart_values": []}
    root = etree.fromstring(zf.read("word/footnotes.xml"))
    failures: list[dict[str, Any]] = []
    num_restart_values: list[str] = []
    if "word/settings.xml" in names:
        settings_root = etree.fromstring(zf.read("word/settings.xml"))
        num_restart_values.extend(settings_root.xpath(".//w:footnotePr/w:numRestart/@w:val", namespaces=NS))
    if "word/document.xml" in names:
        document_root = etree.fromstring(zf.read("word/document.xml"))
        num_restart_values.extend(document_root.xpath(".//w:sectPr/w:footnotePr/w:numRestart/@w:val", namespaces=NS))
    restart_by_page_detected = "eachPage" in num_restart_values
    footnotes = [node for node in root.xpath(".//w:footnote", namespaces=NS) if not node.get(qn("type"))]
    for index, footnote in enumerate(footnotes, start=1):
        paragraphs = footnote.xpath("./w:p", namespaces=NS)
        for paragraph in paragraphs:
            text = paragraph_text(paragraph)
            if not text:
                continue
            spacing = paragraph.find("w:pPr/w:spacing", namespaces=NS)
            if spacing is None or spacing.get(qn("before")) != "0" or spacing.get(qn("after")) != "0" or spacing.get(qn("line")) != LINE_SINGLE:
                failures.append({"footnote": index, "field": "spacing", "actual": etree.tostring(spacing, encoding="unicode") if spacing is not None else None, "expected": "0 before/after, single"})
            hanging = p_value(paragraph, "w:pPr/w:ind", "hangingChars")
            if hanging != "150":
                failures.append({"footnote": index, "field": "hangingChars", "actual": str(hanging), "expected": "150"})
            for run in paragraph.xpath("./w:r[.//w:t]", namespaces=NS):
                props = run_props(run)
                if props["size"] != SMALL_FIVE_SIZE or props["eastAsia"] != "宋体" or props["ascii"] != "Times New Roman":
                    failures.append({"footnote": index, "field": "run_font", "actual": props, "expected": "小五宋体/Times New Roman"})
                    break
            break
    return {
        "count": len(footnotes),
        "failures": failures,
        "restart_by_page_detected": restart_by_page_detected,
        "num_restart_values": num_restart_values,
    }


def split_values_after_label(text: str) -> list[str]:
    if "：" in text:
        value = text.split("：", 1)[1]
    elif ":" in text:
        value = text.split(":", 1)[1]
    else:
        value = ""
    return [item.strip() for item in re.split(r"[;；]", value) if item.strip()]


def cjk_char_count(text: str) -> int:
    return len(re.findall(r"[\u4e00-\u9fff]", text))


def extract_short_field_value(text: str, label_pattern: str) -> str:
    match = re.search(label_pattern + r"[\s:：]*([^\n]{1,40})", text)
    if not match:
        return ""
    value = match.group(1)
    value = re.sub(r"^[：:\s_—\-]+", "", value)
    value = re.sub(r"(作者姓名|指导教师|专业类别|专业领域|培养学院|申请学位|论文题目).*$", "", value)
    return value.strip()


def audit_required_content(body: etree._Element) -> dict[str, Any]:
    paragraphs = [paragraph_text(p) for p in body.xpath("./w:p", namespaces=NS)]
    document_text = "\n".join(paragraphs)
    audit: dict[str, Any] = {
        "chinese_keywords": {"present": False, "count": 0, "separator_ok": True},
        "english_keywords": {"present": False, "count": 0, "separator_ok": True},
        "classification": {"chinese_present": False, "english_present": False, "chinese_count": 0},
        "author_biography": {"present": bool(re.search(r"作者简历|作者简介", document_text)), "missing_fields": []},
        "warnings": [],
    }

    for text in paragraphs:
        if re.match(r"关键词[:：]", text):
            values = split_values_after_label(text)
            audit["chinese_keywords"] = {
                "present": True,
                "count": len(values),
                "separator_ok": "；" in text or len(values) <= 1,
            }
        elif re.match(r"Keywords[:：]", text, flags=re.IGNORECASE):
            values = split_values_after_label(text)
            audit["english_keywords"] = {
                "present": True,
                "count": len(values),
                "separator_ok": ";" in text or len(values) <= 1,
            }
        elif re.match(r"分类号[:：]", text):
            values = split_values_after_label(text)
            audit["classification"]["chinese_present"] = bool(values or re.search(r"分类号[:：]\s*\S+", text))
            audit["classification"]["chinese_count"] = len(values) if values else int(audit["classification"]["chinese_present"])
        elif re.match(r"Classification[:：]", text, flags=re.IGNORECASE):
            values = split_values_after_label(text)
            audit["classification"]["english_present"] = bool(values or re.search(r"Classification[:：]\s*\S+", text, flags=re.IGNORECASE))

    cn_kw = audit["chinese_keywords"]
    if not cn_kw["present"]:
        audit["warnings"].append("未检测到中文关键词。")
    elif not (3 <= cn_kw["count"] <= 5):
        audit["warnings"].append(f"中文关键词数量为 {cn_kw['count']}，模板要求 3-5 个。")
    if not cn_kw["separator_ok"]:
        audit["warnings"].append("中文关键词疑似未使用中文分号分隔。")

    en_kw = audit["english_keywords"]
    if not en_kw["present"]:
        audit["warnings"].append("未检测到英文 Keywords。")
    elif not (1 <= en_kw["count"] <= 5):
        audit["warnings"].append(f"英文关键词数量为 {en_kw['count']}，模板要求最多 5 个。")
    if not en_kw["separator_ok"]:
        audit["warnings"].append("英文关键词疑似未使用英文分号分隔。")

    if not audit["classification"]["chinese_present"]:
        audit["warnings"].append("未检测到中文分类号内容。")
    elif not (1 <= audit["classification"]["chinese_count"] <= 2):
        audit["warnings"].append(f"中文分类号数量为 {audit['classification']['chinese_count']}，模板要求 1-2 个。")
    if not audit["classification"]["english_present"]:
        audit["warnings"].append("未检测到英文 Classification 内容。")

    if audit["author_biography"]["present"]:
        expected_patterns = {
            "出生年月": r"出生年月|出生日期",
            "学位经历": r"学士|硕士|博士|攻读",
            "学术成果": r"学术成果|论文|著作|专利",
            "科研项目": r"科研项目|项目编号|资助来源",
            "获奖情况": r"获奖|奖项|奖励",
        }
        missing = [label for label, pattern in expected_patterns.items() if not re.search(pattern, document_text)]
        audit["author_biography"]["missing_fields"] = missing
        if missing:
            audit["warnings"].append(f"作者简历缺少或未检测到字段：{', '.join(missing)}。")
    else:
        audit["warnings"].append("未检测到作者简历。")

    return audit


def audit_front_matter_fields(body: etree._Element) -> dict[str, Any]:
    paragraphs = [paragraph_text(p) for p in body.xpath("./w:p", namespaces=NS)]
    first_text = "\n".join(paragraphs[:80])
    full_text = "\n".join(paragraphs)
    required_patterns = {
        "chinese_thesis_title": r"学位论文中文题名|题\s*名",
        "english_thesis_title": r"Title of Dissertation|英文题名|英文标题",
        "author_name": r"作者姓名|作\s*者\s*姓\s*名",
        "supervisor": r"指导教师|指\s*导\s*教\s*师",
        "professional_category": r"专业类别|专\s*业\s*类\s*别",
        "professional_field": r"专业领域|专\s*业\s*领\s*域",
        "submission_date": r"XX年XX月|\d{4}\s*年\s*\d{1,2}\s*月|XX,\s*XX",
        "english_submission_statement": r"A Dissertation Submitted to|In Partial Fulfillment|For The Degree",
        "classification_number": r"中图分类号",
        "udc": r"\bUDC\b",
        "school_code": r"学校代码\s*10356|学校代码",
        "secrecy_level": r"密级",
        "research_direction": r"研究方向|研\s*究\s*方\s*向",
        "training_school": r"培养学院|培\s*养\s*学\s*院",
        "degree_request": r"申请学位|申\s*请\s*学\s*位",
        "originality_statement": r"独创性声明|原创性声明",
        "copyright_authorization": r"版权使用授权书",
        "author_signature": r"学位论文作者签名",
        "supervisor_signature": r"导师签名",
    }
    placeholder_patterns = {
        "generic_xxx": r"\bXXX\b|X{2,}",
        "date_placeholder": r"XX年XX月|XX,\s*XX|年\s*月\s*日",
        "category_placeholder": r"专业类别名称",
        "field_placeholder": r"专业领域名称",
        "research_direction_placeholder": r"XXXXXXXX",
    }
    missing = [label for label, pattern in required_patterns.items() if not re.search(pattern, first_text, flags=re.IGNORECASE)]
    placeholder_hits = [label for label, pattern in placeholder_patterns.items() if re.search(pattern, first_text)]
    research_direction_value = extract_short_field_value(first_text, r"研究方向|研\s*究\s*方\s*向")
    research_direction_cjk_count = cjk_char_count(research_direction_value)
    audit = {
        "present_fields": [label for label in required_patterns if label not in missing],
        "missing_fields": missing,
        "placeholder_hits": placeholder_hits,
        "signature_date_placeholders": len(re.findall(r"年\s*月\s*日", full_text)),
        "research_direction_value": research_direction_value,
        "research_direction_cjk_count": research_direction_cjk_count,
        "research_direction_length_ok": (not research_direction_value) or research_direction_cjk_count <= 12,
        "warnings": [],
    }
    if missing:
        audit["warnings"].append(f"封面/前置页缺少或未检测到字段：{', '.join(missing)}。")
    if placeholder_hits:
        audit["warnings"].append(f"封面/前置页仍含占位内容：{', '.join(placeholder_hits)}。")
    if research_direction_value and research_direction_cjk_count > 12:
        audit["warnings"].append(f"研究方向疑似超过 12 个汉字：{research_direction_cjk_count} 个。")
    return audit


def expand_citation_group(group: str) -> list[int]:
    numbers: list[int] = []
    for part in re.split(r"[,，]\s*", group):
        if not part:
            continue
        if "-" in part:
            start_text, end_text = part.split("-", 1)
            if start_text.isdigit() and end_text.isdigit():
                start, end = int(start_text), int(end_text)
                if start <= end:
                    numbers.extend(range(start, end + 1))
                else:
                    numbers.extend([start, end])
        elif part.isdigit():
            numbers.append(int(part))
    return numbers


def run_is_superscript(run: etree._Element) -> bool:
    node = run.find("w:rPr/w:vertAlign", namespaces=NS)
    return node is not None and node.get(qn("val")) == "superscript"


def paragraph_citation_superscript_issue(paragraph: etree._Element) -> bool:
    chunks: list[tuple[str, bool]] = []
    for run in paragraph.xpath("./w:r[.//w:t]", namespaces=NS):
        run_text = "".join(run.xpath(".//w:t/text()", namespaces=NS))
        if run_text:
            chunks.append((run_text, run_is_superscript(run)))
    text = "".join(chunk for chunk, _ in chunks)
    if not re.search(r"\[\d+(?:[-,，]\s*\d+)*\]", text):
        return False
    char_superscript: list[bool] = []
    for run_text, is_super in chunks:
        char_superscript.extend([is_super] * len(run_text))
    for match in re.finditer(r"\[\d+(?:[-,，]\s*\d+)*\]", text):
        if not all(char_superscript[match.start():match.end()]):
            return True
    return False


def audit_references_and_citations(body: etree._Element) -> dict[str, Any]:
    reference_numbers: list[int] = []
    citation_numbers_in_order: list[int] = []
    citation_groups: list[str] = []
    non_superscript_samples: list[str] = []
    chinese_comma_citation_samples: list[str] = []
    citation_after_punctuation_samples: list[str] = []
    in_references = False

    for paragraph in body.xpath("./w:p", namespaces=NS):
        text = paragraph_text(paragraph)
        if re.fullmatch(r"参考文献", text):
            in_references = True
            continue
        if in_references and re.fullmatch(r"致\s*谢|附录.*|作者简历", text):
            in_references = False

        if in_references:
            match = re.match(r"\[(\d+)\]", text)
            if match:
                reference_numbers.append(int(match.group(1)))
        else:
            groups = re.findall(r"\[(\d+(?:[-,，]\s*\d+)*)\]", text)
            if groups:
                citation_groups.extend(groups)
                for group in groups:
                    citation_numbers_in_order.extend(expand_citation_group(group))
                    if "，" in group and len(chinese_comma_citation_samples) < 10:
                        chinese_comma_citation_samples.append(text[:120])
                if re.search(r"[，。；：,.!?;:]\s*\[\d+(?:[-,，]\s*\d+)*\]", text) and len(citation_after_punctuation_samples) < 10:
                    citation_after_punctuation_samples.append(text[:120])
                if paragraph_citation_superscript_issue(paragraph) and len(non_superscript_samples) < 10:
                    non_superscript_samples.append(text[:120])

    expected_references = list(range(1, max(reference_numbers) + 1)) if reference_numbers else []
    missing_reference_numbers = sorted(set(expected_references) - set(reference_numbers))
    duplicate_reference_numbers = sorted(num for num, count in Counter(reference_numbers).items() if count > 1)
    max_reference = max(reference_numbers) if reference_numbers else 0
    out_of_range_citations = sorted({num for num in citation_numbers_in_order if num < 1 or num > max_reference})
    cited_numbers = set(citation_numbers_in_order)
    uncited_reference_numbers = sorted(set(reference_numbers) - cited_numbers)
    first_seen: list[int] = []
    for num in citation_numbers_in_order:
        if num not in first_seen:
            first_seen.append(num)
    first_seen_inversions = []
    highest_seen = 0
    for pos, num in enumerate(first_seen, start=1):
        if num < highest_seen:
            first_seen_inversions.append({"position": pos, "number": num, "previous_max": highest_seen})
            if len(first_seen_inversions) >= 20:
                break
        highest_seen = max(highest_seen, num)

    return {
        "reference_entry_count": len(reference_numbers),
        "reference_numbers_min": min(reference_numbers) if reference_numbers else None,
        "reference_numbers_max": max_reference if reference_numbers else None,
        "reference_numbers_consecutive": reference_numbers == expected_references,
        "missing_reference_numbers": missing_reference_numbers,
        "duplicate_reference_numbers": duplicate_reference_numbers,
        "citation_group_count": len(citation_groups),
        "citation_number_count_expanded": len(citation_numbers_in_order),
        "unique_cited_numbers_count": len(cited_numbers),
        "out_of_range_citations": out_of_range_citations,
        "uncited_reference_numbers": uncited_reference_numbers,
        "first_seen_order_sample": first_seen[:30],
        "first_seen_inversions": first_seen_inversions,
        "non_superscript_citation_samples": non_superscript_samples,
        "chinese_comma_citation_samples": chinese_comma_citation_samples,
        "citation_after_punctuation_samples": citation_after_punctuation_samples,
    }


def audit_reference_type_markers(body: etree._Element) -> dict[str, Any]:
    type_counts: Counter[str] = Counter()
    missing_type_samples: list[str] = []
    chinese_punctuation_samples: list[str] = []
    missing_space_after_punctuation_samples: list[str] = []
    many_authors_without_abbrev_samples: list[str] = []
    in_references = False
    for paragraph in body.xpath("./w:p", namespaces=NS):
        text = paragraph_text(paragraph)
        if re.fullmatch(r"参考文献", text):
            in_references = True
            continue
        if in_references and re.fullmatch(r"致\s*谢|附录.*|作者简历", text):
            in_references = False
        if not in_references:
            continue
        if not re.match(r"\[\d+\]", text):
            continue
        markers = re.findall(r"\[(M|J|C|D|P|EB|R|N|A|S)(?:/OL)?\]", text)
        if markers:
            type_counts.update(markers)
        elif len(missing_type_samples) < 10:
            missing_type_samples.append(text[:140])
        if re.search(r"[，；：。]", text) and len(chinese_punctuation_samples) < 10:
            chinese_punctuation_samples.append(text[:140])
        if re.search(r"[.,:;](?!\s|$|/)", text) and len(missing_space_after_punctuation_samples) < 10:
            missing_space_after_punctuation_samples.append(text[:140])
        author_part = re.sub(r"^\[\d+\]\s*", "", text).split(".", 1)[0]
        author_count = len([part for part in re.split(r",|，", author_part) if part.strip()])
        if author_count > 3 and not re.search(r"等|et\s+al", author_part, flags=re.IGNORECASE) and len(many_authors_without_abbrev_samples) < 10:
            many_authors_without_abbrev_samples.append(text[:140])
    return {
        "type_counts": dict(type_counts),
        "unique_type_count": len(type_counts),
        "missing_type_samples": missing_type_samples,
        "chinese_punctuation_samples": chinese_punctuation_samples,
        "missing_space_after_punctuation_samples": missing_space_after_punctuation_samples,
        "many_authors_without_abbrev_samples": many_authors_without_abbrev_samples,
    }


def audit_appendix_numbering(body: etree._Element) -> dict[str, Any]:
    appendices: list[str] = []
    appendix_items: list[str] = []
    in_appendix = False
    for paragraph in body.xpath("./w:p", namespaces=NS):
        text = paragraph_text(paragraph)
        appendix_match = re.match(r"附录\s*([A-ZＡ-Ｚ])", text)
        if appendix_match:
            appendices.append(appendix_match.group(1))
            in_appendix = True
            continue
        if in_appendix and re.fullmatch(r"致\s*谢|作者简历|参考文献", text):
            in_appendix = False
        if not in_appendix:
            continue
        for match in re.finditer(r"(图|表)([A-ZＡ-Ｚ])\.(\d+)|式[(（]([A-ZＡ-Ｚ])-(\d+)[)）]", text):
            appendix_items.append(match.group(0))
    duplicate_appendices = sorted(label for label, count in Counter(appendices).items() if count > 1)
    expected = [chr(ord("A") + idx) for idx in range(len(appendices))]
    normalized = [chr(ord("A") + (ord(label) - ord("Ａ"))) if "Ａ" <= label <= "Ｚ" else label for label in appendices]
    sequence_ok = normalized == expected
    return {
        "appendix_count": len(appendices),
        "appendix_labels": appendices,
        "sequence_ok": sequence_ok,
        "duplicate_appendices": duplicate_appendices,
        "appendix_object_labels": appendix_items,
    }


def sequence_audit(items: list[dict[str, Any]]) -> dict[str, Any]:
    by_chapter: dict[int, list[int]] = {}
    duplicates: list[str] = []
    seen: set[tuple[int, int]] = set()
    for item in items:
        key = (item["chapter"], item["number"])
        if key in seen:
            duplicates.append(item["label"])
        seen.add(key)
        by_chapter.setdefault(item["chapter"], []).append(item["number"])

    chapter_gaps: list[dict[str, Any]] = []
    order_issues: list[dict[str, Any]] = []
    for chapter, numbers in sorted(by_chapter.items()):
        expected = list(range(1, max(numbers) + 1)) if numbers else []
        missing = sorted(set(expected) - set(numbers))
        if missing:
            chapter_gaps.append({"chapter": chapter, "missing": missing, "present": numbers})
        for index, number in enumerate(numbers[1:], start=2):
            if number < numbers[index - 2]:
                order_issues.append({"chapter": chapter, "position": index, "number": number, "previous": numbers[index - 2]})
                break

    return {
        "count": len(items),
        "labels": [item["label"] for item in items],
        "duplicates": duplicates,
        "chapter_gaps": chapter_gaps,
        "order_issues": order_issues,
    }


def audit_object_numbering(body: etree._Element) -> dict[str, Any]:
    figures: list[dict[str, Any]] = []
    tables: list[dict[str, Any]] = []
    equations: list[dict[str, Any]] = []

    for paragraph in body.xpath("./w:p", namespaces=NS):
        text = paragraph_text(paragraph)
        if classify(text, "") == "caption":
            match = re.match(r"([图表])\s*(\d+)[.-](\d+)\s+", text)
            if match:
                item = {
                    "label": f"{match.group(1)}{match.group(2)}.{match.group(3)}",
                    "chapter": int(match.group(2)),
                    "number": int(match.group(3)),
                    "text": text[:120],
                }
                if match.group(1) == "图":
                    figures.append(item)
                else:
                    tables.append(item)
        eq_match = re.fullmatch(r"[(（](\d+)-(\d+)[)）]", text)
        if eq_match:
            equations.append({
                "label": f"({eq_match.group(1)}-{eq_match.group(2)})",
                "chapter": int(eq_match.group(1)),
                "number": int(eq_match.group(2)),
                "text": text,
            })

    return {
        "figures": sequence_audit(figures),
        "tables": sequence_audit(tables),
        "equations": sequence_audit(equations),
    }


def audit_equation_references(body: etree._Element, object_audit: dict[str, Any]) -> dict[str, Any]:
    equation_labels = set(object_audit.get("equations", {}).get("labels", []))
    equation_references: list[str] = []
    malformed_samples: list[str] = []
    for paragraph in body.xpath("./w:p", namespaces=NS):
        text = paragraph_text(paragraph)
        for match in re.finditer(r"式\s*[(（](\d+)-(\d+)[)）]", text):
            equation_references.append(f"({match.group(1)}-{match.group(2)})")
        for match in re.finditer(r"式\s*[\[](\d+)-(\d+)[\]]|公式\s*[(（](\d+)-(\d+)[)）]", text):
            if len(malformed_samples) < 10:
                malformed_samples.append(match.group(0))
    referenced = set(equation_references)
    return {
        "reference_count": len(equation_references),
        "referenced_labels": sorted(referenced),
        "missing_equation_labels": sorted(referenced - equation_labels),
        "unreferenced_equation_labels": sorted(equation_labels - referenced),
        "malformed_reference_samples": malformed_samples,
    }


def audit_heading_numbering(body: etree._Element) -> dict[str, Any]:
    chapter_numbers: list[int] = []
    trailing_dot_samples: list[str] = []
    too_deep_samples: list[str] = []
    malformed_samples: list[str] = []
    for paragraph in body.xpath("./w:p", namespaces=NS):
        text = paragraph_text(paragraph)
        chapter_match = re.match(r"第\s*(\d+)\s*章\s+", text)
        if chapter_match:
            chapter_numbers.append(int(chapter_match.group(1)))
            continue
        if re.match(r"\d+(?:\.\d+)+\.\s*", text):
            trailing_dot_samples.append(text[:120])
        section_match = re.match(r"(\d+(?:\.\d+)+)[\s　]", text)
        if section_match:
            depth = section_match.group(1).count(".") + 1
            if depth >= 4:
                too_deep_samples.append(text[:120])
        elif re.match(r"\d+(?:\.\d+)+", text):
            malformed_samples.append(text[:120])
    expected_chapters = list(range(1, max(chapter_numbers) + 1)) if chapter_numbers else []
    return {
        "chapter_numbers": chapter_numbers,
        "chapter_sequence_ok": chapter_numbers == expected_chapters,
        "missing_chapters": sorted(set(expected_chapters) - set(chapter_numbers)),
        "trailing_dot_samples": trailing_dot_samples[:10],
        "too_deep_samples": too_deep_samples[:10],
        "malformed_samples": malformed_samples[:10],
    }


def validate_docx(docx_path: Path, source_path: Path | None = None) -> dict[str, Any]:
    report: dict[str, Any] = {
        "docx": str(docx_path),
        "source": str(source_path) if source_path else None,
        "counts": Counter(),
        "failures": [],
        "warnings": [],
    }
    with zipfile.ZipFile(docx_path, "r") as zf:
        names = zf.namelist()
        root = parse_xml(zf, "word/document.xml")
        body = root.find("w:body", namespaces=NS)
        if body is None:
            raise ValueError("word/document.xml is missing body")

        zone = "front"
        for paragraph in body.xpath("./w:p", namespaces=NS):
            text = paragraph_text(paragraph)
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
            report["counts"][kind] += 1
            if kind == "heading1":
                report["failures"].extend(check_paragraph(paragraph, text=text, kind=kind, expected={"alignment": "center", "line": LINE_SINGLE, "lineRule": "auto", "before": PT_24, "after": PT_18, "firstLine": "0", "size": THREE_SIZE, "eastAsia": "黑体", "ascii": "Arial"}))
            elif kind == "heading2":
                report["failures"].extend(check_paragraph(paragraph, text=text, kind=kind, expected={"alignment": "left", "line": LINE_20PT, "lineRule": "exact", "before": PT_24, "after": PT_6, "firstLine": "0", "size": FOUR_SIZE, "eastAsia": "黑体", "ascii": "Arial"}))
            elif kind == "heading3":
                report["failures"].extend(check_paragraph(paragraph, text=text, kind=kind, expected={"alignment": "left", "line": LINE_20PT, "lineRule": "exact", "before": PT_12, "after": PT_6, "firstLine": "0", "size": THIRTEEN_PT_SIZE, "eastAsia": "黑体", "ascii": "Arial"}))
            elif kind in {"front_title_cn", "post_title"}:
                report["failures"].extend(check_paragraph(paragraph, text=text, kind=kind, expected={"alignment": "center", "line": LINE_SINGLE, "lineRule": "auto", "before": PT_24, "after": PT_18, "firstLine": "0", "size": THREE_SIZE, "eastAsia": "黑体", "ascii": "黑体"}))
            elif kind == "front_title_en":
                report["failures"].extend(check_paragraph(paragraph, text=text, kind=kind, expected={"alignment": "center", "line": LINE_SINGLE, "lineRule": "auto", "before": PT_24, "after": PT_18, "firstLine": "0", "size": THREE_SIZE, "eastAsia": "Arial", "ascii": "Arial"}))
            elif kind == "keyword_cn":
                report["failures"].extend(check_paragraph(paragraph, text=text, kind=kind, expected={"alignment": "left", "line": LINE_20PT, "lineRule": "exact", "before": LINE_20PT, "after": "0", "firstLine": "0"}))
                report["failures"].extend(check_keyword_runs(paragraph, text=text, english=False))
            elif kind == "keyword_en":
                report["failures"].extend(check_paragraph(paragraph, text=text, kind=kind, expected={"alignment": "left", "line": LINE_20PT, "lineRule": "exact", "before": LINE_20PT, "after": "0", "firstLine": "0"}))
                report["failures"].extend(check_keyword_runs(paragraph, text=text, english=True))
            elif kind == "caption":
                report["failures"].extend(check_paragraph(paragraph, text=text, kind=kind, expected={"alignment": "center", "line": LINE_SINGLE, "lineRule": "auto", "before": PT_6, "after": PT_12, "firstLine": "0", "size": TABLE_FONT_SIZE, "eastAsia": "宋体", "ascii": "Times New Roman"}))
            elif kind == "note":
                report["failures"].extend(check_paragraph(paragraph, text=text, kind=kind, expected={"alignment": "both", "line": LINE_SINGLE, "lineRule": "auto", "before": PT_6, "after": PT_12, "firstLineChars": "200", "size": FIVE_SIZE, "eastAsia": "宋体", "ascii": "Times New Roman"}))
            elif kind == "body" and p_style(paragraph) == STYLE_BODY:
                report["failures"].extend(check_paragraph(paragraph, text=text, kind=kind, expected={"alignment": "both", "line": LINE_20PT, "lineRule": "exact", "firstLineChars": "200", "size": SMALL_FOUR_SIZE, "eastAsia": "宋体", "ascii": "Times New Roman"}))
            elif kind == "reference_entry":
                report["failures"].extend(check_paragraph(paragraph, text=text, kind=kind, expected={"alignment": "both", "line": LINE_16PT, "lineRule": "exact", "before": PT_3, "after": "0", "hangingChars": "200", "size": FIVE_SIZE, "eastAsia": "宋体", "ascii": "Times New Roman"}))

        table_counts, table_failures, continuation = validate_tables(body)
        report["counts"].update(table_counts)
        report["failures"].extend(table_failures)
        report["continuation_review"] = continuation
        footnote_audit = audit_footnotes(zf, names)
        report["footnote_audit"] = footnote_audit
        report["failures"].extend(footnote_audit["failures"])
        if footnote_audit["count"] and not footnote_audit["restart_by_page_detected"]:
            report["warnings"].append("检测到脚注，但未检测到脚注编号按页重启设置；需 WPS 复核脚注编号。")
        required_content_audit = audit_required_content(body)
        report["required_content_audit"] = required_content_audit
        report["warnings"].extend(required_content_audit["warnings"])
        front_matter_audit = audit_front_matter_fields(body)
        report["front_matter_audit"] = front_matter_audit
        report["warnings"].extend(front_matter_audit["warnings"])
        citation_audit = audit_references_and_citations(body)
        report["reference_citation_audit"] = citation_audit
        reference_type_audit = audit_reference_type_markers(body)
        report["reference_type_audit"] = reference_type_audit
        appendix_audit = audit_appendix_numbering(body)
        report["appendix_numbering_audit"] = appendix_audit
        heading_audit = audit_heading_numbering(body)
        report["heading_numbering_audit"] = heading_audit
        object_audit = audit_object_numbering(body)
        report["object_numbering_audit"] = object_audit
        equation_reference_audit = audit_equation_references(body, object_audit)
        report["equation_reference_audit"] = equation_reference_audit
        if not citation_audit["reference_numbers_consecutive"]:
            report["warnings"].append("参考文献编号不是从 1 开始连续排列，需检查文后参考文献编号。")
        if citation_audit["duplicate_reference_numbers"]:
            report["warnings"].append(f"参考文献存在重复编号：{citation_audit['duplicate_reference_numbers'][:20]}")
        if citation_audit["out_of_range_citations"]:
            report["warnings"].append(f"文内引用编号超出文后参考文献范围：{citation_audit['out_of_range_citations'][:20]}")
        if citation_audit["first_seen_inversions"]:
            report["warnings"].append("文内引用首次出现顺序疑似不符合顺序编码制，需人工核对参考文献顺序。")
        if citation_audit["non_superscript_citation_samples"]:
            report["warnings"].append("检测到疑似未设置为上标的文内引用标记，需 WPS 抽查。")
        if citation_audit["chinese_comma_citation_samples"]:
            report["warnings"].append("检测到多文献引用组疑似使用中文逗号，模板示例使用英文逗号分隔。")
        if citation_audit["citation_after_punctuation_samples"]:
            report["warnings"].append("检测到引用标记疑似位于标点之后，模板要求常见情形下引用置于标点前。")
        if reference_type_audit["missing_type_samples"]:
            report["warnings"].append("部分参考文献条目未检测到文献类型标志，需按 GB/T 7714 核对。")
        if reference_type_audit["chinese_punctuation_samples"]:
            report["warnings"].append("部分参考文献条目疑似使用中文标点，模板要求英文标点。")
        if reference_type_audit["missing_space_after_punctuation_samples"]:
            report["warnings"].append("部分参考文献英文标点后疑似缺少空格。")
        if reference_type_audit["many_authors_without_abbrev_samples"]:
            report["warnings"].append("部分参考文献作者超过 3 位但未检测到“等”或“et al”。")
        if equation_reference_audit["missing_equation_labels"]:
            report["warnings"].append(f"公式引用指向未检测到的公式编号：{equation_reference_audit['missing_equation_labels'][:20]}")
        if equation_reference_audit["malformed_reference_samples"]:
            report["warnings"].append("检测到疑似不符合 `式(章-序号)` 格式的公式引用。")
        if appendix_audit["appendix_count"] and not appendix_audit["sequence_ok"]:
            report["warnings"].append("附录编号疑似未按 A、B、C 顺序排列。")
        if appendix_audit["duplicate_appendices"]:
            report["warnings"].append(f"附录编号存在重复：{appendix_audit['duplicate_appendices']}")
        if not heading_audit["chapter_sequence_ok"]:
            report["warnings"].append(f"章编号顺序疑似异常，缺章：{heading_audit['missing_chapters']}")
        if heading_audit["trailing_dot_samples"]:
            report["warnings"].append("检测到小节标题编号末位带点，模板要求末位数字后不加点号。")
        if heading_audit["too_deep_samples"]:
            report["warnings"].append("检测到四级或更深小节标题，模板一般不建议三级以下节标题。")
        if heading_audit["malformed_samples"]:
            report["warnings"].append("检测到疑似小节标题编号后缺少空格或格式异常。")
        for label, audit_key in [("图", "figures"), ("表", "tables"), ("公式", "equations")]:
            audit = object_audit[audit_key]
            if audit["duplicates"]:
                report["warnings"].append(f"{label}编号存在重复：{audit['duplicates'][:20]}")
            if audit["chapter_gaps"]:
                report["warnings"].append(f"{label}编号存在章节内缺号：{audit['chapter_gaps'][:10]}")
            if audit["order_issues"]:
                report["warnings"].append(f"{label}编号章节内顺序疑似异常：{audit['order_issues'][:10]}")

        package_names = [
            name for name in names
            if name == "word/document.xml"
            or re.fullmatch(r"word/header\d+\.xml", name)
            or re.fullmatch(r"word/footer\d+\.xml", name)
            or name in {"word/footnotes.xml", "word/endnotes.xml"}
        ]
        instr = "\n".join(xml_instr_text(zf.read(name)) for name in package_names)
        header_files = sorted(name for name in names if re.fullmatch(r"word/header\d+\.xml", name))
        header_texts = [xml_text(zf.read(name)) for name in header_files]
        document_text = "".join(root.xpath(".//w:t/text()", namespaces=NS))
        report["package"] = {
            "header_files": len(header_files),
            "has_cjlu_header": any("中国计量大学硕士学位论文" in text for text in header_texts),
            "page_fields": instr.count("PAGE"),
            "toc_fields": instr.count("TOC"),
            "pageref_fields": instr.count("PAGEREF"),
            "seq_fields": instr.count("SEQ"),
            "styleref_fields": instr.count("STYLEREF"),
            "sections": len(root.xpath(".//w:sectPr", namespaces=NS)),
            "page_restarts": len(root.xpath(".//w:pgNumType[@w:start]", namespaces=NS)),
            "placeholder_hits": sorted({pat for pat in [r"\bXXX\b", r"XX年XX月", r"XXXXXXXX"] if re.search(pat, document_text)}),
            "instruction_like_text_count": len(re.findall(r"二号字|三号字|小三号|行距|表格居中|保留原格式", document_text)),
            "field_error_count": len(re.findall(r"错误!|错误！|未定义书签|没有指定样式", document_text)),
            "reference_type_marker_count": len(re.findall(r"\[(?:M|J|C|D|P|EB|R|N|A|S)(?:/OL)?\]", document_text)),
            "unsupported_claim_count": len(re.findall(r"首次|领先|填补空白", document_text)),
            "figure_caption_texts": object_audit["figures"]["count"],
            "table_caption_texts": object_audit["tables"]["count"],
            "citation_like_count": citation_audit["citation_group_count"],
        }
        section_layouts = []
        for section_index, sect in enumerate(root.xpath(".//w:sectPr", namespaces=NS), start=1):
            pg_sz = sect.find("w:pgSz", namespaces=NS)
            pg_mar = sect.find("w:pgMar", namespaces=NS)
            size = {
                "w": pg_sz.get(qn("w")) if pg_sz is not None else None,
                "h": pg_sz.get(qn("h")) if pg_sz is not None else None,
                "orient": pg_sz.get(qn("orient")) if pg_sz is not None else None,
            }
            margins = {key: pg_mar.get(qn(key)) if pg_mar is not None else None for key in DEFAULT_MARGINS}
            pg_num = sect.find("w:pgNumType", namespaces=NS)
            page_number = {
                "fmt": pg_num.get(qn("fmt")) if pg_num is not None else None,
                "start": pg_num.get(qn("start")) if pg_num is not None else None,
            }
            section_layouts.append({"section": section_index, "size": size, "margins": margins, "page_number": page_number})
            if (size["w"], size["h"]) != A4_PGSZ or size["orient"]:
                report["failures"].append({"section": section_index, "field": "page_size", "actual": size, "expected": "A4 portrait 11906 x 16838 twips"})
            if margins != DEFAULT_MARGINS:
                report["warnings"].append(f"第 {section_index} 节页边距/页眉页脚距离不同于当前模板化草稿基准，需 WPS 复核：{margins}")
        report["page_layout"] = {
            "sections": section_layouts,
            "unique_page_sizes": sorted({(item["size"]["w"], item["size"]["h"], item["size"]["orient"]) for item in section_layouts}),
            "unique_margins": sorted({tuple(item["margins"].get(key) for key in DEFAULT_MARGINS) for item in section_layouts}),
        }
        page_number_formats = [item["page_number"] for item in section_layouts if item["page_number"]["fmt"] or item["page_number"]["start"]]
        has_roman_front_numbering = any(item["fmt"] in {"lowerRoman", "upperRoman"} for item in page_number_formats)
        has_main_number_restart = any(
            item["start"] == "1" and item["fmt"] in {None, "decimal"}
            for item in page_number_formats
        )
        report["field_page_audit"] = {
            "toc_fields": report["package"]["toc_fields"],
            "pageref_fields": report["package"]["pageref_fields"],
            "seq_fields": report["package"]["seq_fields"],
            "styleref_fields": report["package"]["styleref_fields"],
            "page_fields": report["package"]["page_fields"],
            "field_error_count": report["package"]["field_error_count"],
            "page_number_formats": page_number_formats,
            "has_roman_front_numbering": has_roman_front_numbering,
            "has_main_number_restart": has_main_number_restart,
        }
        if report["package"]["table_caption_texts"] + report["package"]["figure_caption_texts"] and report["package"]["seq_fields"] == 0:
            report["warnings"].append("检测到图题/表题文本但没有 SEQ 题注域；图表目录生成需 WPS/人工确认。")
        if report["package"]["toc_fields"] == 0:
            report["warnings"].append("未检测到 TOC 目录域；目录可能是普通文本或缺失，需 WPS 生成/刷新确认。")
        if report["package"]["page_fields"] == 0:
            report["warnings"].append("未检测到 PAGE 页码域；页眉页脚页码需 WPS 确认。")
        if not has_roman_front_numbering:
            report["warnings"].append("未检测到前置部分罗马页码格式；需 WPS 检查摘要、目录等页码。")
        if not has_main_number_restart:
            report["warnings"].append("未检测到正文阿拉伯页码从 1 重启；需 WPS 检查第 1 章页码。")
        if report["package"]["placeholder_hits"]:
            report["warnings"].append("检测到封面或前置页占位符；需用户提供真实信息或确认保留。")
        if report["package"]["instruction_like_text_count"]:
            report["warnings"].append("检测到模板说明性文字；需 WPS 确认后再删除。")
        if report["package"]["field_error_count"]:
            report["warnings"].append("检测到 WPS/Word 域错误或未定义书签；需在 WPS 中刷新目录、题注、交叉引用或修复样式。")
        if report["package"]["unsupported_claim_count"]:
            report["warnings"].append("检测到疑似需证据支持的高风险结论表述；需用户确认事实依据。")
        if not report["package"]["has_cjlu_header"]:
            report["failures"].append({"field": "header", "actual": "missing", "expected": "中国计量大学硕士学位论文"})

    if source_path:
        with zipfile.ZipFile(source_path, "r") as source_zf:
            source_root = parse_xml(source_zf, "word/document.xml")
            source_chars = len("".join(source_root.xpath(".//w:t/text()", namespaces=NS)))
        output_chars = len("".join(root.xpath(".//w:t/text()", namespaces=NS)))
        report["content_length"] = {"source_chars": source_chars, "output_chars": output_chars, "delta": output_chars - source_chars}
        if abs(output_chars - source_chars) > max(200, source_chars * 0.02):
            report["warnings"].append("输出文本长度与原稿差异超过阈值；需检查是否有内容丢失或新增。")

    report["counts"] = dict(report["counts"])
    report["status"] = "pass" if not report["failures"] else "fail"
    return report


def main() -> int:
    parser = argparse.ArgumentParser(description="Validate a formatted CJLU thesis DOCX.")
    parser.add_argument("docx", type=Path, help="Generated formatted DOCX")
    parser.add_argument("--source", type=Path, help="Optional original source DOCX for text-length preservation check")
    parser.add_argument("--json-out", type=Path, help="Optional JSON output path")
    args = parser.parse_args()

    if not args.docx.exists():
        raise SystemExit(f"Input not found: {args.docx}")
    if args.source and not args.source.exists():
        raise SystemExit(f"Source not found: {args.source}")

    report = validate_docx(args.docx, args.source)
    payload = json.dumps(report, ensure_ascii=False, indent=2)
    if args.json_out:
        args.json_out.parent.mkdir(parents=True, exist_ok=True)
        args.json_out.write_text(payload + "\n", encoding="utf-8")
    print(payload)
    return 0 if report["status"] == "pass" else 1


if __name__ == "__main__":
    raise SystemExit(main())
