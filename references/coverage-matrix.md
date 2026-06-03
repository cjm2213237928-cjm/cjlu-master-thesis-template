# CJLU Template Coverage Matrix

Use this matrix in every report. `automatic` means the skill should modify the generated DOCX directly. `audit` means the skill should inspect and report. `wps-confirm` means WPS must be used as the final authority before claiming completion. `user-content` means the skill must not invent missing content.

| Template Area | Coverage | Evidence Expected |
| --- | --- | --- |
| New output file, original unchanged | automatic | Output path differs from input; input file timestamp unchanged when checked. |
| Chinese cover | audit + user-content + wps-confirm | Required fields detected; template instruction bubbles reported; WPS visual screenshot if edited. |
| English title page | audit + user-content + wps-confirm | English title/author/degree/date detected or reported missing. |
| Originality statement and authorization | audit + user-content | Statement pages detected; signature/date fields reported if blank. |
| Template explanatory/example text | audit + user-content + wps-confirm | Parenthesized instructions, placeholder examples, and visible guidance text counted and reported; delete only after confirmation. |
| Chinese front information page | audit + user-content + wps-confirm | classification, UDC, school code, secrecy level, author/supervisor/degree fields checked; research direction length checked against the 12-Chinese-character template limit. |
| Chinese abstract title/body | automatic | title 3rd-size 黑体, body 小四宋体/Times, 20 pt line spacing, 2-char first-line indent. |
| Chinese keywords/classification | automatic + audit | labels and text formatted; missing classification and 1-2 classification-value rule reported. |
| English abstract title/body | automatic | title 3rd-size Arial, body 小四 Times, 20 pt line spacing, 2-char first-line indent. |
| English keywords/classification | automatic + audit | labels and text formatted; missing classification reported. |
| Table of contents | automatic + wps-confirm | title and entry styles normalized; WPS refresh required. |
| Unresolved fields and bookmarks | audit + wps-confirm | Word/WPS field errors such as undefined bookmarks or missing style text are detected and sent to WPS refresh/fix. |
| Figure/table list | automatic when present + wps-confirm | title/body formatted; WPS field generation/refresh required. |
| Symbols and abbreviations list | automatic when present | title/body formatted when section exists. |
| Chapter headings | automatic | 三号黑体/Arial, centered, 24 pt before, 18 pt after. |
| First-level section headings | automatic | 四号黑体/Arial, left, 20 pt line spacing, 24 pt before, 6 pt after. |
| Second-level section headings | automatic | 13 pt 黑体/Arial, left, 20 pt line spacing, 12 pt before, 6 pt after. |
| In-section headings | automatic | body-size bold, left, template spacing. |
| Body paragraphs | automatic | 小四宋体/Times, justified, 2-char first-line indent, 20 pt line spacing. |
| Figure captions | automatic | 11 pt 宋体/Times, centered, 6 pt before, 12 pt after, single spacing. |
| Figure numbering consistency | audit | detect duplicate labels, chapter-level gaps, and chapter-level order anomalies; do not silently renumber. |
| Figure placement and relationship to text | audit + wps-confirm | figure-after-first-mention, no duplicate table presentation, same-page caption/body, and continuation candidates reported. |
| Figure notes | automatic | 五号宋体/Times, justified, 2-char first-line indent, 6 pt before, 12 pt after. |
| Text inside figures | audit + wps-confirm | Cannot safely edit image/vector internals; flag for WPS/manual check. |
| Map and figure compliance | audit + user-content | map compliance, figure readability, terminology, symbols, units, and abbreviations are reported for user review. |
| Table captions | automatic | 11 pt 宋体/Times, centered, 6 pt before, 12 pt after, single spacing. |
| Table numbering consistency | audit | detect duplicate labels, chapter-level gaps, and chapter-level order anomalies; do not silently renumber. |
| Table placement and relationship to text | audit + wps-confirm | table-after-first-mention, no duplicate figure presentation, title position, and continuation candidates reported. |
| Table body text | automatic | 11 pt 宋体/Times, row/column centered by default, long text justified. |
| Table semantic structure | audit + user-content | three-line-table suitability, header direction, data direction, quantity/unit labels, and statistical signs are checked without rewriting data. |
| Table borders | automatic | top/bottom 1.5 pt single lines; header/helper horizontal lines 1 pt single. |
| Table notes | automatic | 五号宋体/Times, justified, 2-char first-line indent, 6 pt before, 12 pt after. |
| Continuation table repeat header | automatic + wps-confirm | repeated header row set; WPS pagination review required. |
| Explicit continuation label `续` | wps-confirm | Add only after WPS confirms a table crosses pages. |
| Displayed equations | automatic where detectable | centered, 6 pt before, 6 pt after, single spacing. |
| Equation numbering | audit + wps-confirm | detect `(章-序号)` pattern; placement often needs WPS/manual review. |
| Equation numbering consistency | audit | detect duplicate labels, chapter-level gaps, and chapter-level order anomalies; do not silently renumber. |
| Footnotes | automatic when present | 小五宋体/Times, hanging indent 1.5 chars, 0 before/after, single spacing. |
| In-text citation markers | automatic + audit | superscript formatting is applied automatically; sequence/order remains audit-only. |
| Reference heading | automatic | 三号黑体, centered, 24 pt before, 18 pt after. |
| Reference entries | automatic | 五号宋体/Times, justified, 3 pt before, 0 after, 16 pt line spacing, hanging 2 chars. |
| Reference type-specific examples | audit + user-content | type markers and common GB/T 7714 examples for books, articles, dissertations, patents, online resources, reports, newspapers, archives, and standards checked. |
| Reference order and GB/T 7714 punctuation | audit + user-content | report likely issues; do not rewrite bibliographic content automatically. |
| Appendices | automatic when present + audit | titles formatted; appendix numbering and object numbering checked. |
| Conclusion or concluding remarks | automatic + audit + user-content | title/body formatted; unsupported claims and chapter-summary repetition reported, not rewritten. |
| Acknowledgements | automatic | title and body formatted. |
| Acknowledgements one-page limit | audit + wps-confirm | WPS pagination confirms whether acknowledgement stays within one page. |
| Author biography | automatic + audit | title/body formatted; academic achievements should use reference style. |
| Author biography required facts | audit + user-content | birth/date, degree history, thesis-related achievements, projects, and awards checked; missing facts reported. |
| Headers/footers | audit + wps-confirm | template header text/current title and page-number style verified in WPS. |
| Page-number restarts | audit + wps-confirm | Roman/front and Arabic/main numbering checked in WPS. |
| PDF export | wps-confirm | Export only when explicitly requested. |
