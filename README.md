# 中国计量大学硕士论文模板 Skill

> English version follows the Chinese version.

## 中文说明

这是一个用于 Codex 的中国计量大学硕士论文模板排版 skill。它面向 WPS `.docx` 论文草稿，目标是在不覆盖原稿的前提下生成新的排版版 `.docx`，并同时生成 Markdown 格式报告、JSON 验证报告和 WPS 终检清单。

### 功能范围

- 按模板规则处理标题、正文、摘要、关键词、分类号、图题、表题、表注、脚注、参考文献、附录、致谢和作者简历。
- 自动审计图、表、公式、参考文献、脚注、页眉页码、目录域、题注域、续表候选和模板占位内容。
- 默认输出新的 `.docx` 文件；只有在用户明确要求时才生成 PDF。
- 以 WPS 的最终显示效果作为视觉判断标准。

### 模板资产说明

本仓库包含完整体验所需的学校模板资产：

- `assets/硕士学位论文模板.doc`
- `assets/硕士学位论文模板.pdf`

这两个文件分别作为模板源和 WPS 视觉核对依据。下载者安装本 skill 后，可以直接运行资产完整性自检和排版流程。

### 使用方式

把本目录放入 Codex skills 目录后，可通过 `$cjlu-master-thesis-template` 调用。默认排版命令为：

```bash
python scripts/format_thesis_docx.py "/path/to/thesis.docx"
```

输出文件默认写入输入 `.docx` 同级的 `排版输出/` 文件夹。

### 自检

维护或发布前运行：

```bash
python scripts/audit_skill_coverage.py --json
```

发布前应满足：

- `status` 为 `pass`
- `warnings` 为空
- `failures` 为空
- 所有 `completion_gates` 都为 `true`

## English

This is a Codex skill for formatting China Jiliang University master's thesis drafts. It targets WPS `.docx` drafts and generates a new formatted `.docx` without overwriting the original file. It also creates a Markdown formatting report, JSON validation reports, and a WPS final-check checklist.

### Scope

- Formats headings, body text, abstracts, keywords, classifications, figure captions, table captions, table notes, footnotes, references, appendices, acknowledgements, and author biography sections according to the template rules.
- Audits figures, tables, equations, references, footnotes, headers/footers, page numbering, TOC fields, caption fields, continuation-table candidates, and visible template placeholders.
- Generates a new `.docx` by default. PDF export is performed only when explicitly requested.
- Treats WPS rendering as the final visual authority.

### Template Assets

This repository includes the school template assets required for the full workflow:

- `assets/硕士学位论文模板.doc`
- `assets/硕士学位论文模板.pdf`

These files are used as the template source and WPS visual reference. After installing this skill, users can run the asset integrity self-check and the formatting workflow directly.

### Usage

Place this directory under your Codex skills directory and invoke it with `$cjlu-master-thesis-template`. The default formatting command is:

```bash
python scripts/format_thesis_docx.py "/path/to/thesis.docx"
```

Outputs are written by default to a `排版输出/` folder next to the input `.docx`.

### Self-Check

Before maintenance or release, run:

```bash
python scripts/audit_skill_coverage.py --json
```

Before publishing, require:

- `status` is `pass`
- `warnings` is empty
- `failures` is empty
- every `completion_gates` value is `true`
