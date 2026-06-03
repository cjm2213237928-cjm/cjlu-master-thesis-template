# Typography And Table Rules

Use these rules in the default source-copy formatting route. WPS rendering is the authority.

## Fonts And Sizes

- Chinese body text: 小四号/12 pt 宋体 where the template body style is used.
- English and numbers in body text: 小四号/12 pt Times New Roman.
- Chapter headings: keep existing `Thesis Heading 1/2/3` styles; do not add automatic numbering when heading text already includes numbers.
- Front/back matter headings such as `摘  要`, `Abstract`, `参考文献`, and `致谢`: use the existing `前置后置标题` style.
- Table captions: Chinese text uses 11 pt 宋体; English and numbers use 11 pt Times New Roman; centered; 6 pt before, 12 pt after; single line spacing; no automatic numbering.
- Table notes beginning with `注：`: Chinese text uses 五号/10.5 pt 宋体; English and numbers use 五号/10.5 pt Times New Roman; justified; first-line indent 2 characters; 6 pt before, 12 pt after; single line spacing.
- Reference entries: 宋体 + Times New Roman, 10.5 to 11 pt, stable line spacing.

## Table Formatting

Apply these rules to thesis data tables, not to cover-page form tables:

- Table top and bottom borders: single line, 1.5 pt.
- Second table line and auxiliary lines: single line, 1 pt.
- Prefer three-line tables without vertical lines. Use auxiliary horizontal lines only when needed for readability; use another table form only when a three-line table cannot express the data clearly.
- Table titles should be noun phrases and self-explanatory.
- Table headers should read left-to-right, data should read top-to-bottom, and parameters with units should use `量名称/单位符号`.
- Table text Chinese font: 11 pt 宋体 unless there is an explicitly confirmed special case.
- Table text English/numeric font: 11 pt Times New Roman unless there is an explicitly confirmed special case.
- Wide data tables with seven or more columns: keep 11 pt and flag for WPS layout review instead of shrinking the font.
- Header row: bold, centered horizontally and vertically.
- Body cells: vertically centered. Horizontally center by default; use justified alignment for long prose cells where centering is visually unsuitable.
- Cell margins: add modest inner padding so text does not touch borders.
- Paragraph spacing inside cells: 3 pt before, 3 pt after, single line spacing.
- Repeat the first row as a header row across pages so WPS can show continued tables correctly.
- Preserve existing table content, row/column count, formulas, and notes.

Cover-page and front-matter form/spacer tables are handled separately: preserve the template/WPS layout and report them as skipped front-matter tables instead of applying data-table rules.

## Continuation Tables

WPS pagination decides whether a table actually crosses pages. Programmatic DOCX processing cannot reliably know the final WPS page break without opening the file in WPS.

Default behavior:

- Automatically set the first row of each data table as a repeating header row.
- Flag all large tables and wide tables in the report for WPS continuation-table review.
- During WPS final inspection, verify whether any table crosses a page and whether the repeated header is acceptable.
- Add explicit `续表` text only after WPS pagination is confirmed, because adding it before pagination can create wrong labels or shift page breaks.

## Safety

- Do not shrink tables below readable size just to force one-page fit.
- Do not delete table columns, rows, notes, significance marks, or source notes.
- Do not convert tables to images unless the user explicitly requests it.
- Do not silently change table meaning, statistical signs, units, variable names, or data orientation.
