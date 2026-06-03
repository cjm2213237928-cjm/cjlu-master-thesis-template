# CJLU Master's Thesis Template Format Spec

This file is the canonical formatting specification for this skill. It is derived from `assets/硕士学位论文模板.doc` and should be treated as the source of truth together with WPS visual checks.

## Global Principles

- Use WPS rendering as the final visual authority.
- Preserve academic content. Do not invent missing author, supervisor, date, classification, appendix, or biography content.
- Generate a new DOCX for every run.
- Do not silently delete visible template instruction text; report it for confirmation.

## Page And Section Structure

- Required or expected structural blocks:
  - Chinese cover.
  - English title page.
  - Originality statement.
  - Copyright authorization statement.
  - Chinese front matter information page.
  - Chinese abstract, keywords, and classification.
  - English abstract, keywords, and classification.
  - Table of contents.
  - Optional figure/table list.
  - Optional symbols and abbreviations list.
  - Main text.
  - References.
  - Optional appendices.
  - Acknowledgements.
  - Author biography.
- Template explanatory text is shown in parentheses only as guidance. In a real thesis output it should be reported for review and removed only after the user/WPS confirms it is not thesis content.
- Front matter uses Roman page numbering in the template examples.
- Main text uses Arabic page numbering.
- The bundled template PDF is A4 portrait. In DOCX XML this should normally appear as page size `11906 x 16838` twips.
- The current WPS template-derived draft uses 3.0 cm top/right/bottom/left margins (`1701` twips each), 2.2 cm header/footer distance (`1247` twips each), and zero gutter. Treat this as the default automatic validation baseline unless WPS visual evidence proves a different school template setting.
- Headers in the template use `中国计量大学硕士学位论文` on the left and the current section/chapter title on the right. Header/footer behavior must be verified in WPS.
- Section breaks and page-number restarts should be checked and repaired only when the WPS layout evidence is clear.

## Cover And Front Pages

- The cover and English title page generally preserve the template layout.
- Main Chinese cover title `硕 士 学 位 论 文`: 一号宋体, bold, centered, 36 pt line spacing.
- Chinese/English thesis title on cover: 二号, Chinese 宋体, English Times New Roman, centered, underlined, 36 pt line spacing.
- Cover form rows: 三号, Chinese 宋体, English Times New Roman; table centered; fixed row height 1.2 cm; cell text centered.
- Submission date on Chinese cover: 小三号, Chinese 宋体, English Times New Roman.
- English title page title: 二号 Times New Roman, centered, 36 pt line spacing.
- English author name: 二号 Times New Roman, centered, 36 pt line spacing.
- English degree type: 二号 Times New Roman, centered, 36 pt line spacing.
- English submission date: 小三号 Times New Roman.
- Originality and authorization pages preserve original template format unless the user explicitly asks for reconstruction.
- The research direction on the Chinese front information page should not exceed 12 Chinese characters; report over-length values instead of rewriting them.

## Front Matter Titles And Body

- Chinese front/back matter titles such as `摘  要`, `目  录`, `图和附表清单`, `符号和缩略语说明`, `参考文献`, `附录A`, `致  谢`, and `作者简历`:
  - 三号黑体.
  - Centered.
  - Single line spacing.
  - 24 pt before, 18 pt after.
- English abstract title `Abstract`:
  - 三号 Arial.
  - Centered.
  - Single line spacing.
  - 24 pt before, 18 pt after.
- Chinese abstract body:
  - 小四号宋体 for Chinese.
  - 小四号 Times New Roman for English and numbers.
  - Justified.
  - First-line indent 2 characters.
  - 20 pt line spacing.
- English abstract body:
  - 小四号 Times New Roman.
  - Justified.
  - First-line indent 2 characters.
  - 20 pt line spacing.
  - Use English punctuation.
- `关键词` and `分类号` labels:
  - 小四号黑体, left aligned, one blank line before in the template.
  - Keyword/classification text: 小四号宋体 for Chinese; 小四号 Times New Roman for English/numbers.
  - Chinese abstract normally uses 3-5 keywords.
  - Chinese keywords separated by Chinese semicolons.
  - Chinese classification normally uses 1-2 classification values.
- `Keywords` and `Classification` labels:
  - 小四号 Times New Roman, bold, left aligned, one blank line before in the template.
  - Keyword/classification text: 小四号 Times New Roman.
  - English abstract normally uses up to 5 corresponding keywords.
  - English keywords separated by English semicolons.
- TOC entries and optional figure/table/symbol list content:
  - Chinese 小四号宋体.
  - English and numbers 小四号 Times New Roman.
  - 20 pt line spacing.
  - List explanatory content: justified, first-line indent 2 characters.

## Main Text

- Chapter title:
  - Chapter number and title separated by 2 Chinese characters.
  - Chinese 三号黑体.
  - English 三号 Arial.
  - Centered.
  - Single line spacing.
  - 24 pt before, 18 pt after.
- Body paragraphs:
  - Chinese 小四号宋体.
  - English and numbers 小四号 Times New Roman.
  - Justified.
  - First-line indent 2 characters.
  - 20 pt line spacing.
  - Mathematical and chemical expressions may override body spacing when needed.
- First-level section title such as `1.1`:
  - Number and title separated by one Chinese character.
  - Chinese 四号黑体.
  - English 四号 Arial.
  - Left aligned.
  - 20 pt line spacing.
  - 24 pt before, 6 pt after.
- Second-level section title such as `1.1.1`:
  - Chinese 13 pt 黑体.
  - English 13 pt Arial.
  - Left aligned.
  - 20 pt line spacing.
  - 12 pt before, 6 pt after.
- Third-level in-section title:
  - Chinese 小四号/12 pt 黑体.
  - English 小四号/12 pt Arial.
  - Left aligned.
  - 20 pt line spacing.
  - 12 pt before, 6 pt after.
- In-section numbered title `（1）`:
  - Same base formatting as body text.
  - Bold.
  - Left aligned.
- In-section numbered title `1）`:
  - Same base formatting as body text.
  - Bold.
  - Left aligned.

## Figures

- Figures should appear immediately after the paragraph where they are first mentioned.
- Figures should not duplicate values that are already fully expressed in a table. Very simple figures may be better described in text; report likely issues instead of rewriting content.
- Figures should be self-explanatory, clear, readable, not rely only on color distinction, and consistent with正文 terminology, symbols, units, and abbreviations.
- Maps in figures must comply with map-management requirements; this is a content/legal review item, not an automatic formatting edit.
- Figure captions:
  - Chinese 11 pt 宋体.
  - English and numbers 11 pt Times New Roman.
  - Centered.
  - 6 pt before, 12 pt after.
  - Single line spacing.
- Figure numbers should be unique within each chapter and normally increase without gaps. Duplicate labels, chapter-level gaps, and order anomalies should be audited rather than silently renumbered.
- Figure sequence, figure caption, and figure body should stay on the same page when possible. Oversized figures may continue on the next page; the continued page should mark `续` after WPS pagination is confirmed.
- Figure notes:
  - Chinese 五号宋体.
  - English 五号 Times New Roman.
  - Justified.
  - First-line indent 2 characters.
  - 6 pt before, 12 pt after.
  - Single line spacing.
- Text inside figures should usually be 小五 or 六号 and clearly readable.
- Subfigures use `(a)`, `(b)`, `(c)`, etc.; subfigure captions follow figure-caption formatting.

## Tables

- Tables should appear immediately after the paragraph where they are first mentioned.
- Tables should be self-explanatory, concise, and not duplicate a figure that presents the same values.
- Table headers should be read left-to-right and data should be read top-to-bottom where possible.
- Table header parameters should include quantity name and unit in the form `量名称/单位符号`.
- Table top and bottom borders: single line, 1.5 pt.
- Second table line and auxiliary lines: single line, 1 pt.
- Table captions:
  - Chinese 11 pt 宋体.
  - English and numbers 11 pt Times New Roman.
  - Centered.
  - 6 pt before, 12 pt after.
  - Single line spacing.
- Table numbers should be unique within each chapter and normally increase without gaps. Duplicate labels, chapter-level gaps, and order anomalies should be audited rather than silently renumbered.
- Table body text:
  - Chinese 11 pt 宋体 unless there is a confirmed special case.
  - English and numbers 11 pt Times New Roman unless there is a confirmed special case.
  - Vertically and horizontally centered by default.
  - Use justified alignment where horizontal centering is not appropriate.
  - 3 pt before, 3 pt after.
  - Single line spacing.
- Table notes:
  - Chinese 五号宋体.
  - English 五号 Times New Roman.
  - Justified.
  - First-line indent 2 characters.
  - 6 pt before, 12 pt after.
  - Single line spacing.
- Continuation tables:
  - Use a continuation-table layout when a large table cannot fit on one page.
  - The following page should mark the table as continued, for example `表5.2续　植物纤维种类及特性`.
  - Table notes appear at the bottom of the continued table.
  - WPS pagination must be checked before inserting explicit continuation labels.

## Expressions And Equations

- Important, complex, or numbered expressions should be displayed on their own centered line.
- Displayed expressions:
  - Centered.
  - 6 pt before, 6 pt after.
  - Single line spacing.
- Equation numbers:
  - Numbered by chapter, e.g. `(3-1)`.
  - Placed at the right end of the expression line.
  - No connector line between expression and number.
- Equation numbers should be unique within each chapter and normally increase without gaps. Duplicate labels, chapter-level gaps, and order anomalies should be audited rather than silently renumbered.
- Long expressions should break after `=`, `+`, `-`, `×`, `/`, `]`, or `}` when needed, with alignment preferably at `=`.
- Inline expressions that are not displayed should be kept to one-line height when possible, for example by using `/` instead of a built-up fraction and negative exponents instead of tall radicals.

## Footnotes And Notes

- Use footnotes only when a specific note is needed and not central to the main argument.
- In-text footnote markers use circled Arabic numerals such as `①`, `②`, `③`, superscripted.
- Footnote numbering restarts by page.
- Footnote body:
  - Marker uses the same circled number, not superscript.
  - One-character space between marker and footnote text.
  - Chinese 小五号宋体.
  - English 小五号 Times New Roman.
  - Left aligned.
  - Hanging indent 1.5 characters.
  - 0 pt before, 0 pt after.
  - Single line spacing.

## References

- Reference heading:
  - 三号黑体.
  - Centered.
  - Single line spacing.
  - 24 pt before, 18 pt after.
- Reference entries:
  - Chinese 五号宋体.
  - Foreign text 五号 Times New Roman.
  - Justified.
  - 3 pt before, 0 pt after.
  - 16 pt line spacing.
  - Hanging indent 2 characters.
- References follow GB/T 7714-2015.
- Reference examples in the template include books, translated works, chapters, journal articles, conference papers, dissertations, patents, electronic resources, arXiv-style online resources, reports, newspapers, archives, and standards. The skill should audit likely type markers and punctuation consistency, not rewrite bibliographic facts.
- Use sequential numeric citation style.
- In-text citations appear as superscript `[序号]`.
- Superscript formatting for existing in-text citation markers may be fixed automatically.
- Reference-list numbering should be consecutive from `[1]`.
- In-text citation numbers should not exceed the reference-list range.
- The first appearance of references should be audited against sequential numeric citation expectations. Reordering references changes scholarly content and should be reported for user confirmation rather than silently changed.
- Multiple nonconsecutive citations use comma separation, e.g. `[3, 6, 8]`.
- Consecutive citations use a hyphen range, e.g. `[2-6]`.
- Repeated citations to the same book/dissertation may include page numbers outside the brackets.
- Reference punctuation should use English punctuation; one space follows English punctuation.
- For more than three authors, list the first three then add `, 等` or `, et al`.

## Appendices, Acknowledgements, And Author Biography

- Conclusion or concluding remarks should summarize final findings and limitations, not repeat chapter summaries. It should avoid unsupported claims such as `首次`, `领先`, or `填补空白` unless the user explicitly supports them.

- Appendix title:
  - 三号黑体.
  - Centered.
  - Single line spacing.
  - 24 pt before, 18 pt after.
- Appendices are labeled `附录A`, `附录B`, etc. If there is only one appendix, it is still `附录A`.
- Appendix sequence and title are separated by 2 characters.
- Appendix figures, tables, equations, and references are numbered separately from main text:
  - `图A.1`, `表B.2`, `式(C-3)`, etc.
  - Appendix body paragraphs follow main-body formatting.
- Acknowledgement title:
  - 三号黑体, centered, single line spacing, 24 pt before, 18 pt after.
- Acknowledgement body:
  - Chinese 小四号宋体.
  - English 小四号 Times New Roman.
  - Justified.
  - First-line indent 2 characters.
  - 20 pt line spacing.
- Acknowledgements are limited to one page in the template and should focus on meaningful research/thesis support, funding, collaboration, and guidance. This is a content-length review item.
- Author biography title:
  - 三号黑体, centered, single line spacing, 24 pt before, 18 pt after.
- Author biography body:
  - Chinese 小四号宋体.
  - English 小四号 Times New Roman.
  - Justified.
  - First-line indent 2 characters.
  - 20 pt line spacing.
- Academic achievements in the author biography use the reference-list format.
- Author biography should include birth date, degree history, thesis-related academic achievements, research projects, and awards when applicable. Missing facts are user-content items.

## Manual WPS Confirmation Required

- Cover/front-page reconstruction if required fields are missing or instruction bubbles remain.
- Header/footer content and page-number restarts.
- TOC, figure-list, and table-list field refresh.
- `错误!文档中没有指定样式的文字。` or undefined-bookmark field errors in TOC/captions must be fixed through WPS field/style review.
- Cross-reference and citation field updates.
- Continuation table labels after final WPS pagination.
- PDF export.
