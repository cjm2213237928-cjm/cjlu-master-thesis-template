#!/usr/bin/env python3
"""Self-check the CJLU thesis skill package without touching any thesis draft."""

from __future__ import annotations

import ast
import argparse
import json
import re
import sys
from pathlib import Path


SKILL_ROOT = Path(__file__).resolve().parents[1]

REQUIRED_FILES = [
    "SKILL.md",
    "agents/openai.yaml",
    "assets/硕士学位论文模板.doc",
    "assets/硕士学位论文模板.pdf",
    "references/coverage-matrix.md",
    "references/format-checklist.md",
    "references/sample-comparison.md",
    "references/template-evidence-index.md",
    "references/template-format-spec.md",
    "references/typography-and-tables.md",
    "references/wps-handling.md",
    "scripts/audit_skill_coverage.py",
    "scripts/docx_inventory.py",
    "scripts/format_thesis_docx.py",
    "scripts/make_sample_comparison.py",
    "scripts/make_wps_final_checklist.py",
    "scripts/validate_formatted_docx.py",
]

REPORT_REQUIREMENTS = [
    "Input file and output file paths",
    "Template assets used",
    "Structural checklist",
    "Formatting checklist",
    "Template coverage checklist",
    "Coverage-matrix status",
    "Font and table checklist",
    "Template-instruction and semantic audit",
    "Automatic validation status",
    "WPS final-check checklist path",
    "WPS visual-verification status",
]

MAINTENANCE_REQUIREMENTS = [
    "scripts/audit_skill_coverage.py --json",
    "completion_gates",
    "zero failures",
    "zero warnings",
]

TEMPLATE_DETAIL_REQUIREMENTS = {
    "page margin baseline": ["1701", "1247", "gutter"],
    "cover typography": ["一号宋体", "二号", "underlined", "1.2 cm"],
    "abstract and keywords": ["3-5", "1-2 classification", "Keywords", "Classification"],
    "front information constraints": ["research direction", "12 Chinese characters"],
    "heading hierarchy": ["Chapter title", "First-level section", "Second-level section", "Third-level"],
    "figure placement": ["Figures should appear immediately", "first mentioned"],
    "figure continuation": ["续", "same page"],
    "figure/map compliance": ["Maps in figures", "map-management", "not rely only on color", "Subfigure labels"],
    "table borders and text": ["1.5 pt", "11 pt", "3 pt before", "3 pt after"],
    "table semantic structure": ["three-line", "量名称/单位符号", "top-to-bottom"],
    "equations": ["(3-1)", "right end", "Inline expressions", "式(3-1)"],
    "footnotes": ["circled Arabic", "hanging indent 1.5"],
    "reference examples": ["books", "patents", "newspapers", "standards"],
    "citation order": ["sequential numeric", "first appearance"],
    "conclusion claims": ["首次", "领先", "填补空白"],
    "acknowledgement limit": ["one page", "Acknowledgements"],
    "author biography facts": ["birth date", "degree history", "research projects"],
    "field errors": ["undefined bookmarks", "missing style text"],
}

EVIDENCE_REQUIREMENTS = {
    "E01-page-structure": ["Chinese cover", "Author biography"],
    "E02-cover": ["Chinese cover", "English title page"],
    "E03-originality-authorization": ["Originality statement and authorization"],
    "E04-front-info": ["Chinese front information page"],
    "E05-abstract-keywords": ["Chinese abstract title/body", "English keywords/classification"],
    "E06-toc-lists-symbols": ["Table of contents", "Symbols and abbreviations list"],
    "E07-heading-body": ["Chapter headings", "Body paragraphs"],
    "E08-figures": ["Figure captions", "Figure placement and relationship to text"],
    "E09-tables": ["Table captions", "Table semantic structure", "Continuation table repeat header"],
    "E10-equations": ["Displayed equations", "Equation numbering"],
    "E11-footnotes": ["Footnotes"],
    "E12-citations": ["In-text citation markers", "Reference order and GB/T 7714 punctuation"],
    "E13-reference-list": ["Reference entries", "Reference type-specific examples"],
    "E14-template-use-fields": ["Template explanatory/example text", "Unresolved fields and bookmarks"],
    "E15-conclusion": ["Conclusion or concluding remarks"],
    "E16-appendices": ["Appendices"],
    "E17-acknowledgements": ["Acknowledgements", "Acknowledgements one-page limit"],
    "E18-author-biography": ["Author biography", "Author biography required facts"],
    "E19-header-footer-page-number": ["Headers/footers", "Page-number restarts"],
    "E20-wps-authority": ["PDF export"],
}

IMPLEMENTATION_REQUIREMENTS = {
    "formatter package audit": (
        "scripts/format_thesis_docx.py",
        ["field_error_count", "reference_type_marker_count", "unsupported_claim_count", "instruction_like_text_count"],
    ),
    "formatter markdown audit summary": (
        "scripts/format_thesis_docx.py",
        ["目录域数量", "题注 SEQ 域数量", "PAGE 页码域数量", "前置罗马页码设置", "正文页码从 1 重启", "封面/前置页字段缺失", "研究方向汉字数", "中文关键词数量", "中文分类号数量", "引用组中文逗号样本", "引用置于标点后样本", "章编号顺序正确", "小节编号末位带点样本", "四级或更深标题样本", "脚注格式审计", "脚注按页重启设置", "公式引用审计", "参考文献类型分布", "附录编号顺序", "附录内图表公式编号样本"],
    ),
    "validator deterministic checks": (
        "scripts/validate_formatted_docx.py",
        ["validate_tables", "cell_horizontal_alignment", "header_bold", "audit_footnotes", "restart_by_page_detected", "num_restart_values", "audit_required_content", "chinese_count", "audit_front_matter_fields", "research_direction_cjk_count", "research_direction_length_ok", "audit_references_and_citations", "chinese_comma_citation_samples", "citation_after_punctuation_samples", "audit_reference_type_markers", "chinese_punctuation_samples", "missing_space_after_punctuation_samples", "many_authors_without_abbrev_samples", "audit_appendix_numbering", "audit_heading_numbering", "audit_object_numbering", "audit_equation_references", "equation_reference_audit", "missing_equation_labels", "malformed_reference_samples", "field_page_audit", "has_roman_front_numbering", "has_main_number_restart", "field_error_count"],
    ),
    "wps checklist semantic review": (
        "scripts/make_wps_final_checklist.py",
        ["目录域存在", "前置罗马页码设置已检测", "正文页码从 1 重启设置已检测", "封面/前置页字段缺失", "封面/前置页占位内容", "研究方向长度", "中文封面主标题", "中文/英文论文题名", "封面表单行", "英文题名页", "签名/日期空位", "中文关键词数量", "英文关键词数量", "中文分类号数量", "章编号顺序", "小节编号末位不加点", "标题层级深度", "图位置抽查", "不能仅依赖颜色", "子图抽查", "地图管理要求", "表位置抽查", "表头加粗", "单元格水平居中", "表格语义抽查", "公式引用审计", "脚注格式审计", "脚注编号按页重启", "附录编号顺序", "附录内图表公式编号", "多文献引用分隔符", "引用位置", "参考文献类型分布", "参考文献英文标点检查", "参考文献作者数量检查", "作者简历字段缺失"],
    ),
}


ALLOWED_COVERAGE_PARTS = {
    "automatic",
    "automatic when present",
    "automatic where detectable",
    "audit",
    "wps-confirm",
    "user-content",
}

MIN_ASSET_BYTES = {
    "assets/硕士学位论文模板.doc": 100_000,
    "assets/硕士学位论文模板.pdf": 100_000,
}


def markdown_h2_sections(path: Path) -> list[str]:
    sections: list[str] = []
    for line in path.read_text(encoding="utf-8").splitlines():
        match = re.match(r"^##\s+(.+?)\s*$", line)
        if match:
            sections.append(match.group(1))
    return sections


def coverage_records_from_markdown(path: Path) -> list[tuple[str, str, str]]:
    records: list[tuple[str, str, str]] = []
    for line in path.read_text(encoding="utf-8").splitlines():
        if not line.startswith("| "):
            continue
        cells = [cell.strip() for cell in line.strip().strip("|").split("|")]
        if len(cells) < 3 or cells[0] in {"Template Area", "---"}:
            continue
        records.append((cells[0], cells[1], cells[2]))
    return records


def coverage_rows_from_markdown(path: Path) -> list[str]:
    return [record[0] for record in coverage_records_from_markdown(path)]


def invalid_coverage_parts(coverage: str) -> list[str]:
    parts = [part.strip() for part in coverage.split("+")]
    return [part for part in parts if part not in ALLOWED_COVERAGE_PARTS]


def coverage_rows_from_formatter(path: Path) -> list[str]:
    tree = ast.parse(path.read_text(encoding="utf-8"))
    for node in tree.body:
        if isinstance(node, ast.Assign):
            for target in node.targets:
                if isinstance(target, ast.Name) and target.id == "COVERAGE_ROWS":
                    value = ast.literal_eval(node.value)
                    return [item[0] for item in value]
    raise RuntimeError("COVERAGE_ROWS not found in format_thesis_docx.py")


def evidence_rows_from_formatter(path: Path) -> set[str]:
    source = path.read_text(encoding="utf-8")
    match = re.search(r"evidence\s*=\s*\{(?P<body>.*?)\n\s*\}", source, re.S)
    if not match:
        return set()
    return set(re.findall(r'^\s*"([^"]+)"\s*:', match.group("body"), re.M))


def coverage_rows_from_evidence_index(path: Path) -> set[str]:
    rows: set[str] = set()
    in_map = False
    for line in path.read_text(encoding="utf-8").splitlines():
        if line.strip() == "## Coverage Row Map":
            in_map = True
            continue
        if in_map and line.startswith("## "):
            break
        if not in_map or not line.startswith("| "):
            continue
        cells = [cell.strip() for cell in line.strip().strip("|").split("|")]
        if len(cells) >= 2 and cells[0] not in {"Coverage Row", "---"}:
            rows.add(cells[0])
    return rows


def main() -> int:
    parser = argparse.ArgumentParser(description="Self-check CJLU thesis skill coverage.")
    parser.add_argument("--json", action="store_true", help="Emit machine-readable audit summary.")
    args = parser.parse_args()

    failures: list[str] = []
    warnings: list[str] = []

    for relative in REQUIRED_FILES:
        path = SKILL_ROOT / relative
        if not path.exists():
            failures.append(f"missing required file: {relative}")

    for relative, min_bytes in MIN_ASSET_BYTES.items():
        path = SKILL_ROOT / relative
        if path.exists() and path.stat().st_size < min_bytes:
            failures.append(f"template asset unexpectedly small: {relative} ({path.stat().st_size} bytes)")

    script_files = [relative for relative in REQUIRED_FILES if relative.startswith("scripts/") and relative.endswith(".py")]
    for relative in script_files:
        path = SKILL_ROOT / relative
        if not path.exists():
            continue
        try:
            ast.parse(path.read_text(encoding="utf-8"))
        except SyntaxError as exc:
            failures.append(f"script syntax error: {relative}: {exc}")

    skill_text = (SKILL_ROOT / "SKILL.md").read_text(encoding="utf-8")
    for relative in REQUIRED_FILES:
        if relative in {"SKILL.md", "agents/openai.yaml"}:
            continue
        if relative not in skill_text:
            warnings.append(f"SKILL.md does not directly mention {relative}")

    for phrase in REPORT_REQUIREMENTS:
        if phrase not in skill_text:
            failures.append(f"report requirement missing from SKILL.md: {phrase}")
    for phrase in MAINTENANCE_REQUIREMENTS:
        if phrase not in skill_text:
            failures.append(f"maintenance requirement missing from SKILL.md: {phrase}")

    reference_text = "\n".join(
        (SKILL_ROOT / relative).read_text(encoding="utf-8")
        for relative in [
            "references/template-format-spec.md",
            "references/format-checklist.md",
            "references/typography-and-tables.md",
            "references/wps-handling.md",
        ]
    )
    for label, required_terms in TEMPLATE_DETAIL_REQUIREMENTS.items():
        missing_terms = [term for term in required_terms if term not in reference_text]
        if missing_terms:
            failures.append(f"template detail requirement missing for {label}: {missing_terms}")

    evidence_text = (SKILL_ROOT / "references/template-evidence-index.md").read_text(encoding="utf-8")
    evidence_index_rows = coverage_rows_from_evidence_index(SKILL_ROOT / "references/template-evidence-index.md")
    spec_sections = markdown_h2_sections(SKILL_ROOT / "references/template-format-spec.md")
    coverage_records = coverage_records_from_markdown(SKILL_ROOT / "references/coverage-matrix.md")
    matrix_rows = coverage_rows_from_markdown(SKILL_ROOT / "references/coverage-matrix.md")
    formatter_rows = coverage_rows_from_formatter(SKILL_ROOT / "scripts/format_thesis_docx.py")
    evidence_rows = evidence_rows_from_formatter(SKILL_ROOT / "scripts/format_thesis_docx.py")

    missing_in_formatter = [row for row in matrix_rows if row not in formatter_rows]
    extra_in_formatter = [row for row in formatter_rows if row not in matrix_rows]
    missing_specific_evidence = [row for row in matrix_rows if row not in evidence_rows]
    extra_specific_evidence = sorted(row for row in evidence_rows if row not in matrix_rows)
    missing_in_evidence_index = [row for row in matrix_rows if row not in evidence_index_rows]
    extra_in_evidence_index = [row for row in evidence_index_rows if row not in matrix_rows]
    invalid_coverage = {
        area: invalid_coverage_parts(coverage)
        for area, coverage, _ in coverage_records
        if invalid_coverage_parts(coverage)
    }
    empty_evidence_expected = [area for area, _, expected in coverage_records if not expected.strip()]
    missing_spec_sections_in_evidence = [section for section in spec_sections if section not in evidence_text]

    if missing_in_formatter:
        failures.append(f"coverage rows missing in formatter: {missing_in_formatter}")
    if extra_in_formatter:
        failures.append(f"formatter coverage rows not in matrix: {extra_in_formatter}")
    if len(matrix_rows) != len(set(matrix_rows)):
        failures.append("coverage matrix has duplicate template areas")
    if len(formatter_rows) != len(set(formatter_rows)):
        failures.append("formatter COVERAGE_ROWS has duplicate template areas")
    if missing_in_evidence_index:
        failures.append(f"coverage rows missing in evidence index map: {missing_in_evidence_index}")
    if extra_in_evidence_index:
        failures.append(f"evidence index map rows not in coverage matrix: {extra_in_evidence_index}")
    for evidence_id, required_rows in EVIDENCE_REQUIREMENTS.items():
        if evidence_id not in evidence_text:
            failures.append(f"template evidence id missing: {evidence_id}")
        for row in required_rows:
            if row not in matrix_rows:
                failures.append(f"evidence requirement row missing from matrix: {evidence_id} -> {row}")
            if row not in evidence_text:
                failures.append(f"evidence requirement row not cited in evidence index: {evidence_id} -> {row}")
    for label, (relative, terms) in IMPLEMENTATION_REQUIREMENTS.items():
        source = (SKILL_ROOT / relative).read_text(encoding="utf-8")
        missing_terms = [term for term in terms if term not in source]
        if missing_terms:
            failures.append(f"implementation requirement missing for {label}: {missing_terms}")
    if missing_specific_evidence:
        warnings.append(
            "coverage rows using generic report evidence: "
            + ", ".join(missing_specific_evidence[:20])
            + (" ..." if len(missing_specific_evidence) > 20 else "")
        )
    if extra_specific_evidence:
        failures.append(f"formatter specific evidence rows not in coverage matrix: {extra_specific_evidence}")
    if invalid_coverage:
        failures.append(f"coverage matrix has invalid coverage modes: {invalid_coverage}")
    if empty_evidence_expected:
        failures.append(f"coverage matrix rows missing evidence expected text: {empty_evidence_expected}")
    if missing_spec_sections_in_evidence:
        failures.append(f"template spec sections not cited in evidence index: {missing_spec_sections_in_evidence}")

    summary = {
        "status": "fail" if failures else "pass",
        "skill_root": str(SKILL_ROOT),
        "spec_sections": len(spec_sections),
        "coverage_rows": len(matrix_rows),
        "evidence_index_rows": len(evidence_index_rows),
        "specific_evidence_rows": len(evidence_rows),
        "required_files": len(REQUIRED_FILES),
        "script_files": len(script_files),
        "asset_bytes": {
            relative: (SKILL_ROOT / relative).stat().st_size
            for relative in MIN_ASSET_BYTES
            if (SKILL_ROOT / relative).exists()
        },
        "warnings": warnings,
        "failures": failures,
        "completion_gates": {
            "required_files_present": not any(item.startswith("missing required file:") for item in failures),
            "template_assets_nonempty": not any(item.startswith("template asset unexpectedly small:") for item in failures),
            "script_syntax_ok": not any(item.startswith("script syntax error:") for item in failures),
            "skill_report_requirements_present": not any(item.startswith("report requirement missing") for item in failures),
            "template_detail_terms_present": not any(item.startswith("template detail requirement missing") for item in failures),
            "coverage_matrix_matches_formatter": not missing_in_formatter and not extra_in_formatter,
            "coverage_matrix_matches_evidence_index": not missing_in_evidence_index and not extra_in_evidence_index,
            "formatter_specific_evidence_complete": not missing_specific_evidence and not extra_specific_evidence,
            "coverage_modes_valid": not invalid_coverage,
            "spec_sections_cited_in_evidence_index": not missing_spec_sections_in_evidence,
        },
    }
    if args.json:
        print(json.dumps(summary, ensure_ascii=False, indent=2))
        return 0 if not failures else 1

    print(f"Skill root: {SKILL_ROOT}")
    print(f"Spec sections: {len(spec_sections)}")
    print(f"Coverage rows: {len(matrix_rows)}")
    print(f"Evidence index rows: {len(evidence_index_rows)}")
    print(f"Specific evidence rows: {len(evidence_rows)}")
    print(f"Warnings: {len(warnings)}")
    for item in warnings:
        print(f"WARNING: {item}")

    if failures:
        print(f"Failures: {len(failures)}")
        for item in failures:
            print(f"FAIL: {item}")
        return 1

    print("Skill coverage self-check passed.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
