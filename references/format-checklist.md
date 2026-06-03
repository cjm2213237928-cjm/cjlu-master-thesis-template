# Format Checklist

Use this checklist for every full formatting run. The canonical details are in `template-format-spec.md`; mark each item as `present`, `fixed`, `missing`, `needs user content`, `needs WPS confirmation`, or `not applicable`.

## Structure

- Cover page.
- English title page.
- Originality statement and authorization page.
- Chinese front-matter information page.
- Chinese abstract.
- Chinese keywords.
- Chinese classification.
- English abstract.
- English keywords.
- English classification.
- Table of contents.
- Figure/table list when needed.
- Symbols and abbreviations list when needed.
- Main text.
- Chapter and section hierarchy.
- Figures and figure captions.
- Tables and table captions.
- Equations and equation numbering.
- Footnotes or endnotes.
- References.
- Acknowledgements.
- Appendices.
- Author biography.
- Template explanatory text and example-only placeholder text are removed only after confirmation, not silently kept in final thesis content.

## Page Layout

- Page size is A4 portrait (`11906 x 16838` twips in DOCX XML).
- Page margins match the WPS template-derived baseline unless WPS visual evidence says otherwise: top/right/bottom/left `1701` twips, header/footer `1247` twips, gutter `0`.
- Section breaks separate front matter, main text, references, acknowledgements, and appendices when needed.
- Headers and footers match the template section behavior.
- Page numbering style and restart points match the template.
- Front matter and main text page numbering are separated when the template requires it.
- Front matter uses Roman page numbers when applicable.
- Main text uses Arabic page numbers.
- Header left side follows the template text `中国计量大学硕士学位论文`; right side follows current title/section behavior.
- TOC, figure/table list, caption, PAGE, PAGEREF, SEQ, and STYLEREF fields do not show unresolved WPS/Word errors.

## Typography And Paragraphs

- Chinese body text uses the template body style.
- English and numeric text do not break the surrounding style.
- Body fonts are 宋体 for Chinese and Times New Roman for English/numeric text.
- Body字号 follows the template body size: 小四号/12 pt.
- Body line spacing is 20 pt, with first-line indent 2 characters and justified alignment.
- Chapter headings use 三号黑体/Arial, centered, 24 pt before and 18 pt after.
- First-level section headings use 四号黑体/Arial, left aligned, 24 pt before and 6 pt after.
- Second-level section headings use 13 pt 黑体/Arial, left aligned, 12 pt before and 6 pt after.
- Lower in-section headings use 小四号/12 pt 黑体/Arial or body-bold rules as specified in the template.
- Paragraph indentation, line spacing, before/after spacing, and alignment match the template.
- Lists and numbering are consistent and not manually broken.
- No accidental empty paragraphs create visual gaps.

## Front Matter

- Chinese abstract title uses 三号黑体, centered, 24 pt before, 18 pt after, single line spacing.
- Chinese abstract body uses 小四号宋体/Times New Roman, justified, first-line indent 2 characters, 20 pt line spacing.
- `关键词` and `分类号` labels use 小四号黑体, left aligned; values use 小四号宋体/Times New Roman.
- English abstract title `Abstract` uses 三号 Arial, centered, 24 pt before, 18 pt after, single line spacing.
- English abstract body uses 小四号 Times New Roman, justified, first-line indent 2 characters, 20 pt line spacing.
- `Keywords` and `Classification` labels use 小四号 Times New Roman bold; values use 小四号 Times New Roman.
- TOC title uses 三号黑体; TOC entries use 小四号宋体/Times New Roman and 20 pt line spacing.
- Figure/table list and symbols/abbreviations list follow the front-matter title/body rules when present.

## Objects

- Figure captions follow the template position, numbering, font, alignment, and spacing.
- Figure numbers are audited for duplicate labels, chapter-level gaps, and chapter-level order anomalies.
- Figures are placed after first mention where practical, and likely figure-before-mention or far-from-mention cases are reported.
- Figures do not simply duplicate table content; likely duplicate figure/table presentation is reported for user review.
- Figure captions, figure sequence, and figure body are kept together where practical; oversized figures requiring `续` are WPS confirmation items.
- Figure-internal terminology, symbols, units, abbreviations, readability, color-only distinction, and map-compliance issues are reported for manual review.
- Subfigure labels use `(a)`, `(b)`, `(c)`, etc., and subfigure captions follow the figure-caption rules.
- Figure notes use 五号宋体/Times New Roman, justified, first-line indent 2 characters, 6 pt before and 12 pt after.
- Figure internal text is readable, usually 小五 or 六号.
- Table captions follow the template position, numbering, font, alignment, and spacing.
- Table numbers are audited for duplicate labels, chapter-level gaps, and chapter-level order anomalies.
- Tables are placed after first mention where practical, and likely table-before-mention or far-from-mention cases are reported.
- Tables do not simply duplicate figure content; likely duplicate figure/table presentation is reported for user review.
- Tables preserve content and readable widths.
- Table headers read left-to-right, data read top-to-bottom, and header quantity/unit labels follow `量名称/单位符号` where applicable.
- Table cell text uses 宋体 for Chinese and Times New Roman for English/numeric text.
- Table top and bottom borders are single lines at 1.5 pt; the second line and auxiliary lines are single lines at 1 pt.
- Table captions use 11 pt 宋体/Times New Roman, centered, 6 pt before and 12 pt after, single line spacing.
- Table body text uses 11 pt 宋体/Times New Roman unless there is a confirmed special case.
- Table body paragraphs use 3 pt before and 3 pt after, single line spacing; cells are vertically centered and horizontally centered by default.
- Long prose cells that are unsuitable for horizontal centering use justified alignment.
- Table notes use 五号/10.5 pt 宋体/Times New Roman, justified, first-line indent 2 characters, 6 pt before and 12 pt after, single line spacing.
- Table header rows are bold, centered, and marked to repeat across pages.
- Large or wide tables are flagged for WPS continuation-table review.
- Cover-page/front-matter form or spacer tables preserve the WPS template layout and are not counted as thesis data tables.
- Equations preserve content and expected numbering.
- Standalone equation numbers are audited for duplicate labels, chapter-level gaps, and chapter-level order anomalies.
- Equation references use the `式(3-1)` pattern and are audited against detected equation labels.
- Displayed equations are centered, 6 pt before and 6 pt after, single line spacing; equation numbers are at the right end.
- Footnotes or endnotes preserve content and numbering.
- Footnotes use circled numeric markers, 小五号宋体/Times New Roman, left aligned, hanging indent 1.5 characters, 0 pt before/after, single line spacing.

## References And Appendices

- Reference heading style matches the template.
- Reference entries use 五号宋体/Times New Roman, justified, 3 pt before, 0 pt after, 16 pt line spacing, hanging indent 2 characters.
- Reference citations follow GB/T 7714-2015 sequential numeric style.
- Reference type markers are audited against the template examples: `[M]`, `[M/OL]`, `[J]`, `[J/OL]`, `[C]`, `[C/OL]`, `[D]`, `[D/OL]`, `[P]`, `[P/OL]`, `[EB/OL]`, `[R]`, `[R/OL]`, `[N]`, `[N/OL]`, `[A]`, `[A/OL]`, `[S]`, `[S/OL]`.
- Reference-list numbering is checked for consecutive numbering from 1.
- In-text citation numbers are checked for out-of-range values relative to the reference list.
- In-text citation markers are automatically set as superscript where detectable.
- The first-seen citation order is audited and reported as a warning when it appears inconsistent with sequential numeric citation style; do not reorder references automatically.
- Appendix headings and numbering match the template.
- Appendix tables, figures, and equations preserve content.
- Conclusion or concluding remarks summarize final findings and limitations and avoid unsupported claims such as `首次`, `领先`, or `填补空白` unless the user confirms evidence.
- Acknowledgement body follows 小四号宋体/Times New Roman, justified, first-line indent 2 characters, 20 pt line spacing.
- Acknowledgements are checked for the template one-page limit in WPS.
- Author biography title and body follow the template; listed academic achievements use reference-list formatting.
- Author biography is checked for expected fields: birth date, degree history, thesis-related achievements, research projects, and awards when applicable.

## Final Checks

- The automatic validator `scripts/validate_formatted_docx.py` reports no failures for deterministic DOCX checks.
- Validator warnings are carried into the Markdown report as WPS/user confirmation items.
- Source and output text length are compared so accidental content loss is visible.
- The generated `.docx` opens in WPS.
- The table of contents can be refreshed in WPS without obvious damage.
- No thesis content disappears during formatting.
- The report lists every unresolved item clearly.
