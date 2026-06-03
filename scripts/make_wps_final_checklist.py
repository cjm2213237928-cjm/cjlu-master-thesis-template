#!/usr/bin/env python3
"""Create a WPS final-check checklist from CJLU formatting reports."""

from __future__ import annotations

import argparse
import json
from datetime import datetime
from pathlib import Path
from typing import Any


def load_json(path: Path | None) -> dict[str, Any]:
    if not path:
        return {}
    return json.loads(path.read_text(encoding="utf-8"))


def checkbox(done: bool) -> str:
    return "[x]" if done else "[ ]"


def make_checklist(
    *,
    docx_path: Path,
    validation: dict[str, Any],
    formatting: dict[str, Any],
    output_path: Path | None = None,
) -> str:
    package = validation.get("package", {})
    page_layout = validation.get("page_layout", {})
    continuation = validation.get("continuation_review", [])
    reference_audit = validation.get("reference_citation_audit", {})
    reference_type_audit = validation.get("reference_type_audit", {})
    object_audit = validation.get("object_numbering_audit", {})
    equation_reference_audit = validation.get("equation_reference_audit", {})
    appendix_audit = validation.get("appendix_numbering_audit", {})
    heading_audit = validation.get("heading_numbering_audit", {})
    field_page_audit = validation.get("field_page_audit", {})
    required_content = validation.get("required_content_audit", {})
    front_matter = validation.get("front_matter_audit", {})
    warnings = validation.get("warnings", [])
    failures = validation.get("failures", [])
    structure = formatting.get("structure_hits", {})
    unresolved = formatting.get("unresolved", [])

    lines: list[str] = [
        "# WPS 终检清单",
        "",
        f"- 生成时间：{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}",
        f"- 待检查 DOCX：`{docx_path}`",
        f"- 自动验收状态：{validation.get('status', '未运行')}",
        f"- 自动验收失败项：{len(failures)}",
        f"- 自动验收警告项：{len(warnings)}",
        f"- 页面尺寸集合：{page_layout.get('unique_page_sizes', '未运行')}",
        f"- 页边距集合：{page_layout.get('unique_margins', '未运行')}",
        "",
        "## 先决条件",
        "",
        f"- {checkbox(not failures)} 自动验收无失败项。若这里未勾选，先回到程序排版修复。",
        f"- {checkbox(bool(docx_path.exists()))} 只打开生成的输出 DOCX，不直接编辑原稿。",
        "- [ ] 在 WPS 中打开后先另存为一个新的终检版文件；不要覆盖原始草稿。",
        "",
        "## 域更新",
        "",
        f"- {checkbox(field_page_audit.get('toc_fields', package.get('toc_fields', 0)) > 0)} 目录域存在：{field_page_audit.get('toc_fields', package.get('toc_fields', 0))} 个。WPS 中更新目录后检查页码是否跳乱。",
        f"- {checkbox(field_page_audit.get('pageref_fields', package.get('pageref_fields', 0)) > 0)} 交叉页码域存在：{field_page_audit.get('pageref_fields', package.get('pageref_fields', 0))} 个。更新域后检查目录页码。",
        f"- {checkbox(field_page_audit.get('page_fields', package.get('page_fields', 0)) > 0)} PAGE 页码域存在：{field_page_audit.get('page_fields', package.get('page_fields', 0))} 个。检查前置罗马页码与正文阿拉伯页码。",
        f"- {checkbox(field_page_audit.get('styleref_fields', package.get('styleref_fields', 0)) > 0)} STYLEREF 页眉动态域存在：{field_page_audit.get('styleref_fields', package.get('styleref_fields', 0))} 个。逐章抽查右侧页眉是否随章节变化。",
        f"- {checkbox(field_page_audit.get('seq_fields', package.get('seq_fields', 0)) > 0)} SEQ 图表题注域存在：{field_page_audit.get('seq_fields', package.get('seq_fields', 0))} 个。",
        f"- {checkbox(field_page_audit.get('field_error_count', package.get('field_error_count', 0)) == 0)} 域错误/未定义书签：{field_page_audit.get('field_error_count', package.get('field_error_count', 0))} 处。若存在，优先在 WPS 中刷新目录、题注和交叉引用。",
        f"- {checkbox(field_page_audit.get('has_roman_front_numbering', False))} 前置罗马页码设置已检测。",
        f"- {checkbox(field_page_audit.get('has_main_number_restart', False))} 正文页码从 1 重启设置已检测。",
    ]
    if package.get("seq_fields", 0) == 0 and (package.get("figure_caption_texts", 0) or package.get("table_caption_texts", 0)):
        lines.append("- [ ] 当前图题/表题是普通文本，不是 SEQ 题注域；如需要图表目录，需在 WPS 中用题注工具补齐或确认不设置图表目录。")

    lines.extend([
        "",
        "## 封面和前置页",
        "",
        f"- {checkbox(not package.get('placeholder_hits'))} 占位符检查：{', '.join(package.get('placeholder_hits', [])) if package.get('placeholder_hits') else '未检测到'}。",
        f"- {checkbox(not front_matter.get('missing_fields'))} 封面/前置页字段缺失：{front_matter.get('missing_fields', [])}。",
        f"- {checkbox(not front_matter.get('placeholder_hits'))} 封面/前置页占位内容：{front_matter.get('placeholder_hits', [])}。",
        f"- {checkbox(front_matter.get('research_direction_length_ok', True))} 研究方向长度：{front_matter.get('research_direction_cjk_count', '未统计')} 个汉字；模板要求不超过 12 个汉字。",
        "- [ ] 中文封面主标题：`硕 士 学 位 论 文` 为一号宋体加粗、居中、36 磅行距。",
        "- [ ] 中文/英文论文题名：二号宋体/Times New Roman、居中、下划线、36 磅行距。",
        "- [ ] 封面表单行：三号宋体/Times New Roman、表格居中、固定行高 1.2 cm、单元格文字居中。",
        "- [ ] 英文题名页：题名、作者、学位类型为二号 Times New Roman、居中、36 磅行距；日期为小三号 Times New Roman。",
        f"- [ ] 签名/日期空位：{front_matter.get('signature_date_placeholders', '未统计')} 处；按学校提交要求手写、电子签或保留空位。",
        f"- {checkbox(package.get('instruction_like_text_count', 0) == 0)} 模板说明文字检查：{package.get('instruction_like_text_count', 0)} 处。",
        f"- {checkbox(3 <= required_content.get('chinese_keywords', {}).get('count', 0) <= 5)} 中文关键词数量：{required_content.get('chinese_keywords', {}).get('count', '未统计')} 个；模板要求 3-5 个。",
        f"- {checkbox(required_content.get('chinese_keywords', {}).get('separator_ok', False))} 中文关键词分隔符：应使用中文分号 `；`。",
        f"- {checkbox(1 <= required_content.get('english_keywords', {}).get('count', 0) <= 5)} 英文关键词数量：{required_content.get('english_keywords', {}).get('count', '未统计')} 个；模板要求最多 5 个。",
        f"- {checkbox(required_content.get('english_keywords', {}).get('separator_ok', False))} 英文关键词分隔符：应使用英文分号 `;`。",
        f"- {checkbox(required_content.get('classification', {}).get('chinese_present', False))} 中文分类号内容已检测。",
        f"- {checkbox(1 <= required_content.get('classification', {}).get('chinese_count', 0) <= 2)} 中文分类号数量：{required_content.get('classification', {}).get('chinese_count', '未统计')} 个；模板要求 1-2 个。",
        f"- {checkbox(required_content.get('classification', {}).get('english_present', False))} 英文 Classification 内容已检测。",
        "- [ ] 检查封面说明气泡/文本框：确认属于模板说明后再删除；不要删除真实作者、导师、日期、题名信息。",
        "- [ ] 检查原创性声明和授权页签名/日期是否按提交要求处理。",
        "",
        "## 页眉页脚和页码",
        "",
        f"- {checkbox(package.get('has_cjlu_header'))} 页眉左侧含 `中国计量大学硕士学位论文`。",
        f"- {checkbox(package.get('page_restarts', 0) >= 2)} 页码重启设置数量：{package.get('page_restarts', 0)}。",
        "- [ ] 抽查前置部分页码为罗马数字，正文第 1 章从阿拉伯数字 1 开始。",
        "- [ ] 抽查参考文献、致谢、作者简历等后置部分页眉页码是否延续正确。",
        f"- {checkbox(heading_audit.get('chapter_sequence_ok', True))} 章编号顺序：{heading_audit.get('chapter_numbers', [])}；缺章 {heading_audit.get('missing_chapters', [])}。",
        f"- {checkbox(not heading_audit.get('trailing_dot_samples'))} 小节编号末位不加点：异常样本 {len(heading_audit.get('trailing_dot_samples', []))} 个。",
        f"- {checkbox(not heading_audit.get('too_deep_samples'))} 标题层级深度：四级或更深标题样本 {len(heading_audit.get('too_deep_samples', []))} 个。",
        "",
        "## 图表和续表",
        "",
        f"- {checkbox(not object_audit.get('figures', {}).get('duplicates') and not object_audit.get('figures', {}).get('chapter_gaps'))} 图编号审计：{object_audit.get('figures', {}).get('count', package.get('figure_caption_texts', 0))} 个；重复 {object_audit.get('figures', {}).get('duplicates', [])}；缺号 {object_audit.get('figures', {}).get('chapter_gaps', [])[:10]}。",
        f"- {checkbox(not object_audit.get('tables', {}).get('duplicates') and not object_audit.get('tables', {}).get('chapter_gaps'))} 表编号审计：{object_audit.get('tables', {}).get('count', package.get('table_caption_texts', 0))} 个；重复 {object_audit.get('tables', {}).get('duplicates', [])}；缺号 {object_audit.get('tables', {}).get('chapter_gaps', [])[:10]}。",
        f"- {checkbox(not object_audit.get('equations', {}).get('duplicates') and not object_audit.get('equations', {}).get('chapter_gaps'))} 公式编号审计：{object_audit.get('equations', {}).get('count', 0)} 个；重复 {object_audit.get('equations', {}).get('duplicates', [])}；缺号 {object_audit.get('equations', {}).get('chapter_gaps', [])[:10]}。",
        f"- {checkbox(not equation_reference_audit.get('missing_equation_labels') and not equation_reference_audit.get('malformed_reference_samples'))} 公式引用审计：引用 {equation_reference_audit.get('reference_count', '未统计')} 处；缺失公式编号 {equation_reference_audit.get('missing_equation_labels', [])[:20]}；格式疑点 {len(equation_reference_audit.get('malformed_reference_samples', []))} 个。",
        "- [ ] 图位置抽查：图应紧跟首次提到的位置，图和表不能重复表达同一组数值。",
        "- [ ] 图题抽查：图序、图题和图尽量同页，跨页图需在次页图序后注明 `续`。",
        "- [ ] 图内容抽查：图中文字清晰，术语、符号、单位与正文一致；不能仅依赖颜色区分关键含义；地图类图片需确认符合地图管理要求。",
        "- [ ] 子图抽查：子图使用 `(a)`、`(b)`、`(c)` 等标记，子图说明遵循图题格式。",
        "- [ ] 表位置抽查：表应紧跟首次提到的位置，表和图不能重复表达同一组数值。",
        "- [ ] 表题抽查：表题 11 磅、居中、段前 6 磅、段后 12 磅。",
        f"- [ ] 表格抽查：数据表 {validation.get('counts', {}).get('data_tables', 0)} 个；表内 11 磅，顶/底线 1.5 磅，内部横线 1 磅，表头加粗，单元格水平居中或必要时两端对齐。",
        "- [ ] 表格语义抽查：三线表适用性、表头横读、数据竖读、量/单位写法、统计符号和数据含义未被排版改动。",
        f"- {checkbox(not validation.get('footnote_audit', {}).get('failures'))} 脚注格式审计：{validation.get('footnote_audit', {}).get('count', package.get('footnote_count', 0))} 条；失败 {len(validation.get('footnote_audit', {}).get('failures', []))} 项。",
        f"- {checkbox(validation.get('footnote_audit', {}).get('count', 0) == 0 or validation.get('footnote_audit', {}).get('restart_by_page_detected', False))} 脚注编号按页重启：{validation.get('footnote_audit', {}).get('restart_by_page_detected', '未统计')}；numRestart={validation.get('footnote_audit', {}).get('num_restart_values', '未统计')}。",
        f"- [ ] 续表候选：{len(continuation)} 个宽表或大表需要 WPS 分页确认。",
    ])
    for item in continuation[:25]:
        lines.append(f"  - [ ] 表 {item.get('table')}：{item.get('rows')} 行 x {item.get('columns')} 列，预览：{item.get('preview')}")
    if len(continuation) > 25:
        lines.append(f"  - [ ] 另有 {len(continuation) - 25} 个候选表未展开。")

    lines.extend([
        "",
        "## 结构项",
        "",
        f"- {checkbox(structure.get('figure_table_list'))} 图和附表清单：{'检测到' if structure.get('figure_table_list') else '未检测到；少量图表可不设，如需设置必须由 WPS 生成/刷新'}。",
        f"- {checkbox(structure.get('symbols_abbrev'))} 符号和缩略语说明：{'检测到' if structure.get('symbols_abbrev') else '未检测到；如论文无大量符号缩略语可不设'}。",
        f"- {checkbox(structure.get('appendix'))} 附录：{'检测到' if structure.get('appendix') else '未检测到；如无附录可不设'}。",
        f"- {checkbox(appendix_audit.get('sequence_ok', True))} 附录编号顺序：{appendix_audit.get('appendix_labels', [])}。",
        f"- [ ] 附录内图表公式编号：{appendix_audit.get('appendix_object_labels', [])[:30]}；应独立使用 `图A.1`、`表B.2`、`式(C-3)` 等格式。",
        f"- {checkbox(structure.get('conclusion'))} 结论/结语：{'检测到' if structure.get('conclusion') else '未检测到；如论文要求结论需补充'}。疑似高风险表述 {package.get('unsupported_claim_count', 0)} 处。",
        f"- {checkbox(structure.get('acknowledgements'))} 致谢：{'检测到' if structure.get('acknowledgements') else '未检测到'}；模板要求 WPS 确认不超过一页。",
        f"- {checkbox(structure.get('author_bio'))} 作者简历：{'检测到' if structure.get('author_bio') else '未检测到；模板包含该页，需按提交要求确认'}。",
        f"- {checkbox(not required_content.get('author_biography', {}).get('missing_fields'))} 作者简历字段缺失：{required_content.get('author_biography', {}).get('missing_fields', [])}。",
        "- [ ] 作者简历字段：出生年月、学位经历、学术成果、科研项目、获奖情况按实际情况保留或补充。",
        "",
        "## 参考文献和引用",
        "",
        f"- {checkbox(reference_audit.get('reference_numbers_consecutive', False))} 文后参考文献编号连续：{reference_audit.get('reference_entry_count', '未统计')} 条，范围 {reference_audit.get('reference_numbers_min', '未统计')} - {reference_audit.get('reference_numbers_max', '未统计')}。",
        f"- {checkbox(not reference_audit.get('out_of_range_citations'))} 文内引用编号越界：{reference_audit.get('out_of_range_citations', [])[:20]}。",
        f"- {checkbox(not reference_audit.get('non_superscript_citation_samples'))} 文内引用上标抽查：疑似未上标样本 {len(reference_audit.get('non_superscript_citation_samples', []))} 个。",
        f"- [ ] 文内引用组数量：{reference_audit.get('citation_group_count', formatting.get('package_audit', {}).get('citation_like_count', package.get('citation_like_count', '未统计')))} 个；检查是否按顺序编码制。",
        f"- [ ] 引用首次出现顺序疑点：{len(reference_audit.get('first_seen_inversions', []))} 个；若存在，需要人工核对参考文献顺序。",
        f"- [ ] 多文献引用分隔符：中文逗号样本 {len(reference_audit.get('chinese_comma_citation_samples', []))} 个；模板示例使用英文逗号和空格，如 `[3, 6, 8]`。",
        f"- [ ] 引用位置：引用标记疑似位于标点后的样本 {len(reference_audit.get('citation_after_punctuation_samples', []))} 个；常见情形应置于标点前。",
        f"- [ ] 未被文内引用的参考文献编号：{reference_audit.get('uncited_reference_numbers', [])[:50]}。",
        f"- [ ] 参考文献类型标志数量：{package.get('reference_type_marker_count', '未统计')} 个；按模板示例覆盖图书、期刊、会议、学位论文、专利、电子资源、报告、报纸、档案、标准等类型。",
        f"- [ ] 参考文献类型分布：{reference_type_audit.get('type_counts', {})}；缺少类型标志样本 {len(reference_type_audit.get('missing_type_samples', []))} 条。",
        f"- [ ] 参考文献英文标点检查：中文标点样本 {len(reference_type_audit.get('chinese_punctuation_samples', []))} 条；英文标点后缺空格样本 {len(reference_type_audit.get('missing_space_after_punctuation_samples', []))} 条。",
        f"- [ ] 参考文献作者数量检查：超过 3 位但未检测到 `等/et al` 的样本 {len(reference_type_audit.get('many_authors_without_abbrev_samples', []))} 条。",
        "- [ ] 参考文献更新编号/交叉引用后，检查正文引用编号和文后条目顺序一致。",
        "- [ ] 检查参考文献英文标点、作者超过 3 位写法、文献类型标志等 GB/T 7714-2015 细节。",
        "",
        "## 未解决项",
        "",
    ])
    if unresolved:
        lines.extend(f"- [ ] {item}" for item in unresolved)
    else:
        lines.append("- [x] 程序报告未列出额外未解决项。")

    if output_path:
        lines.extend(["", f"- 清单文件：`{output_path}`"])
    lines.append("")
    return "\n".join(lines)


def main() -> int:
    parser = argparse.ArgumentParser(description="Build a WPS final-check checklist for a formatted CJLU thesis.")
    parser.add_argument("docx", type=Path)
    parser.add_argument("--validation-json", type=Path, required=True)
    parser.add_argument("--format-json", type=Path, required=True)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()

    content = make_checklist(
        docx_path=args.docx,
        validation=load_json(args.validation_json),
        formatting=load_json(args.format_json),
        output_path=args.output,
    )
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(content, encoding="utf-8")
    print(content)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
