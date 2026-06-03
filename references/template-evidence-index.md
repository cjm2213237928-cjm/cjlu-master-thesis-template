# Template Evidence Index

Use this index to keep `template-format-spec.md`, `format-checklist.md`, and `coverage-matrix.md` traceable to the bundled template assets. The primary evidence is `assets/硕士学位论文模板.doc`; the same content is visually confirmed by `assets/硕士学位论文模板.pdf`.

## Evidence Groups

| Evidence ID | Template Source Evidence | Skill Coverage |
| --- | --- | --- |
| E01-page-structure | DOC text around the first pages lists Chinese cover, English title page, originality statement, authorization statement, front information page, abstracts, TOC, optional figure/table list, optional symbol list, main chapters, references, appendices, acknowledgements, and author biography. PDF has 35 pages with the same sequence. | `Page And Section Structure`; coverage rows for cover/front matter, TOC, lists, main text, references, appendices, acknowledgements, author biography. |
| E02-cover | PDF page 1-2 and DOC cover notes specify: main cover title `硕 士 学 位 论 文`; 一号宋体 bold centered with 36 pt line spacing; thesis title 二号, Chinese 宋体 and English Times New Roman, centered, underlined, 36 pt line spacing; cover form rows 三号宋体/Times New Roman, centered table, fixed 1.2 cm row height; submission date 小三号; English title/author/degree 二号 Times New Roman, centered, 36 pt line spacing. | `Cover And Front Pages`; coverage rows for Chinese cover and English title page. |
| E03-originality-authorization | DOC/PDF page 3 contains originality statement, copyright authorization statement, author/supervisor signature lines, and dates; the page says it should preserve original format. | `Cover And Front Pages`; coverage row `Originality statement and authorization`. |
| E04-front-info | DOC/PDF page 4 contains 中图分类号, UDC, 学校代码 10356, 密级, author, supervisor, professional category/field, research direction, school, degree request; research direction cannot exceed 12 Chinese characters. | `Cover And Front Pages`; coverage row `Chinese front information page`. |
| E05-abstract-keywords | DOC/PDF abstract pages specify Chinese abstract title 三号黑体 centered, 24 pt before, 18 pt after, single spacing; body 小四宋体/Times, justified, 2-character first-line indent, 20 pt line spacing; Chinese keywords 3-5, separated by semicolons; classification 1-2 values. English abstract title is `Abstract`, 三号 Arial; body 小四 Times New Roman; English punctuation; `Keywords` and `Classification` labels are 小四 Times New Roman bold. | `Front Matter Titles And Body`; coverage rows `Chinese abstract title/body`, `Chinese keywords/classification`, `English abstract title/body`, `English keywords/classification`. |
| E06-toc-lists-symbols | DOC/PDF TOC and list pages specify front-matter titles 三号黑体 centered, 24 pt before, 18 pt after, single spacing; entries 小四宋体/Times New Roman, 20 pt line spacing; figure/table list is optional and placed after TOC; symbol/abbreviation list is optional. | `Front Matter Titles And Body`; coverage rows `Table of contents`, `Figure/table list`, `Symbols and abbreviations list`. |
| E07-heading-body | DOC text around Chapter 2 states headings use Arabic hierarchical numbering, dot-separated levels, no trailing dot, generally avoiding third-level and lower section headings; chapter title uses 三号黑体/Arial centered, 24 pt before, 18 pt after; first-level section 四号黑体/Arial left, 24 pt before, 6 pt after; second-level 13 pt 黑体/Arial; third-level 小四/12 pt 黑体/Arial; body 小四宋体/Times, justified, first-line indent 2 characters, 20 pt line spacing. | `Main Text`; coverage rows `Chapter headings`, `First-level section headings`, `Second-level section headings`, `In-section headings`, `Body paragraphs`. |
| E08-figures | DOC text around figure examples specifies: figures should be selected, clear, self-explanatory, consistent in terms/symbols/units, not rely on color distinction, map figures must comply with map regulations; figures follow first mention; figure and table cannot duplicate each other; figure numbering is chapter-based such as 图3.1; sequence and title separated by 2 characters and placed below the figure; subfigures use `(a)`, `(b)`, `(c)`; sequence/title/body should stay on one page when possible, otherwise continued page marks `续`; caption 11 pt 宋体/Times New Roman centered, 6 pt before, 12 pt after, single spacing; figure notes 五号宋体/Times New Roman, justified, 2-character indent, 6 pt before, 12 pt after. | `Figures`; coverage rows `Figure captions`, `Figure numbering consistency`, `Figure placement and relationship to text`, `Figure notes`, `Text inside figures`, `Map and figure compliance`. |
| E09-tables | DOC text around table examples specifies: tables follow first mention; table and figure should not duplicate the same values; prefer three-line tables without vertical lines; top/bottom borders 1.5 pt, second/helper lines 1 pt; table numbering is chapter-based such as 表3.3, sequence and title separated by 2 characters and placed above the table; headers read left-to-right, data top-to-bottom, quantity/unit labels use `量名称/单位符号`; table caption 11 pt 宋体/Times New Roman centered, 6 pt before, 12 pt after; table body 11 pt 宋体/Times New Roman, centered by row/column unless unsuitable then justified, 3 pt before/after, single spacing; notes 五号宋体/Times New Roman with 2-character indent, 6 pt before, 12 pt after; large tables use `续表` after WPS pagination. | `Tables`; coverage rows `Table captions`, `Table numbering consistency`, `Table placement and relationship to text`, `Table body text`, `Table semantic structure`, `Table borders`, `Table notes`, `Continuation table repeat header`, `Explicit continuation label `续``. |
| E10-equations | DOC text around expression examples specifies displayed expressions for important/complex/numbered formulas, centered, 6 pt before/after, single spacing; equation numbers by chapter such as `(3-1)`, right end of the equation line, no connector line; citations use `式(3-1)`; long formulas break after operators or brackets and align at `=` where possible; inline expressions should avoid tall built-up forms where possible. | `Expressions And Equations`; coverage rows `Displayed equations`, `Equation numbering`, `Equation numbering consistency`. |
| E11-footnotes | DOC text around note examples specifies footnotes use circled Arabic markers `①`, `②`, `③`, superscripted in text, numbering restarts by page; footnote body marker is not superscript, followed by one-character space; body 小五宋体/Times New Roman, left aligned, hanging indent 1.5 characters, 0 pt before/after, single spacing. | `Footnotes And Notes`; coverage row `Footnotes`. |
| E12-citations | DOC text in reference-marking section specifies GB/T 7714-2015, sequential numeric citation style, in-text citations as superscript `[序号]`, first author plus 等 when multiple authors, quote citations at superscript position, citation before punctuation in common cases, repeated book/dissertation page numbers outside brackets, nonconsecutive citations separated by comma, consecutive citations as ranges such as `[2-6]`, and final ordering by first appearance. | `References`; coverage rows `In-text citation markers`, `Reference order and GB/T 7714 punctuation`. |
| E13-reference-list | DOC reference section specifies heading 三号黑体 centered, 24 pt before, 18 pt after; entries 五号宋体/Times New Roman, justified, 3 pt before, 0 after, 16 pt line spacing, hanging indent 2 characters; each reference should be kept on one page where possible; English punctuation and one following space; more than 3 authors use first 3 plus `, 等` or `, et al`; examples cover books, translated works, chapters, journals, conferences, dissertations, patents, electronic resources, arXiv-style resources, reports, newspapers, archives, and standards. | `References`; coverage rows `Reference heading`, `Reference entries`, `Reference type-specific examples`, `Reference order and GB/T 7714 punctuation`. |
| E14-template-use-fields | DOC template-use section says style guidance text in parentheses should be deleted in real use; styles are stored in the template style library; figure/table captions should use Word/WPS caption tools with labels `图` and `表`, chapter number included, Heading 1 selected, separator `.`; if `错误!文档中没有指定样式的文字。` appears, edit the StyleRef field; figure/table lists are generated through table-of-figures fields; references may use automatic numbering and cross-references, but final order must be checked manually. | `Manual WPS Confirmation Required`; coverage rows `Template explanatory/example text`, `Unresolved fields and bookmarks`, `Figure/table list`, `Reference order and GB/T 7714 punctuation`, `Headers/footers`, `Page-number restarts`. |
| E15-conclusion | DOC conclusion section states conclusion should summarize final findings and limitations, not repeat chapter summaries, and should avoid unsupported claims such as `首次`, `领先`, or `填补空白`. | `Appendices, Acknowledgements, And Author Biography`; coverage row `Conclusion or concluding remarks`. |
| E16-appendices | DOC appendix section says appendices are optional but, when present, use `附录A`, `附录B`, etc.; even one appendix is `附录A`; title is 三号黑体 centered, 24 pt before, 18 pt after; appendix figures/tables/equations/references are numbered separately, e.g. `图A.1`, `表B.2`, `式(C-3)`. | `Appendices, Acknowledgements, And Author Biography`; coverage row `Appendices`. |
| E17-acknowledgements | DOC acknowledgement section says title 三号黑体 centered, 24 pt before, 18 pt after; body 小四宋体/Times New Roman, justified, 2-character first-line indent, 20 pt line spacing; acknowledgement objects should be meaningful research/thesis support, funding, collaboration, or guidance; acknowledgement is limited to one page. | `Appendices, Acknowledgements, And Author Biography`; coverage rows `Acknowledgements` and `Acknowledgements one-page limit`. |
| E18-author-biography | DOC author biography section says title 三号黑体 centered, 24 pt before, 18 pt after; body 小四宋体/Times New Roman, justified, 2-character first-line indent, 20 pt line spacing; biography includes birth date, degree history, thesis-related academic achievements, research projects, and awards; academic achievements follow reference format. | `Appendices, Acknowledgements, And Author Biography`; coverage rows `Author biography` and `Author biography required facts`. |
| E19-header-footer-page-number | PDF pages show header left text `中国计量大学硕士学位论文`, right side current section/chapter title, Roman page numbers in front matter, Arabic page numbers in main text and back matter; DOC field text includes PAGE and merge-format page fields. | `Page And Section Structure`; coverage rows `Headers/footers` and `Page-number restarts`. |
| E20-wps-authority | DOC metadata says the template was saved by WPS Office, and the user uses WPS; PDF is the visual counterpart of the same template. | `Global Principles` and `WPS Handling`; coverage row `PDF export` and WPS confirmation rows. |

## Coverage Row Map

Every row in `coverage-matrix.md` must appear here. This section intentionally repeats row names exactly so `scripts/audit_skill_coverage.py` can verify traceability.

| Coverage Row | Evidence / Rule |
| --- | --- |
| New output file, original unchanged | Skill core rule and workflow safety rule; not a template visual rule. |
| Chinese cover | E02-cover |
| English title page | E02-cover |
| Originality statement and authorization | E03-originality-authorization |
| Template explanatory/example text | E14-template-use-fields |
| Chinese front information page | E04-front-info |
| Chinese abstract title/body | E05-abstract-keywords |
| Chinese keywords/classification | E05-abstract-keywords |
| English abstract title/body | E05-abstract-keywords |
| English keywords/classification | E05-abstract-keywords |
| Table of contents | E06-toc-lists-symbols |
| Unresolved fields and bookmarks | E14-template-use-fields |
| Figure/table list | E06-toc-lists-symbols and E14-template-use-fields |
| Symbols and abbreviations list | E06-toc-lists-symbols |
| Chapter headings | E07-heading-body |
| First-level section headings | E07-heading-body |
| Second-level section headings | E07-heading-body |
| In-section headings | E07-heading-body |
| Body paragraphs | E07-heading-body |
| Figure captions | E08-figures |
| Figure numbering consistency | E08-figures |
| Figure placement and relationship to text | E08-figures |
| Figure notes | E08-figures |
| Text inside figures | E08-figures |
| Map and figure compliance | E08-figures |
| Table captions | E09-tables |
| Table numbering consistency | E09-tables |
| Table placement and relationship to text | E09-tables |
| Table body text | E09-tables |
| Table semantic structure | E09-tables |
| Table borders | E09-tables |
| Table notes | E09-tables |
| Continuation table repeat header | E09-tables |
| Explicit continuation label `续` | E09-tables |
| Displayed equations | E10-equations |
| Equation numbering | E10-equations |
| Equation numbering consistency | E10-equations |
| Footnotes | E11-footnotes |
| In-text citation markers | E12-citations |
| Reference heading | E13-reference-list |
| Reference entries | E13-reference-list |
| Reference type-specific examples | E13-reference-list |
| Reference order and GB/T 7714 punctuation | E12-citations and E13-reference-list |
| Appendices | E16-appendices |
| Conclusion or concluding remarks | E15-conclusion |
| Acknowledgements | E17-acknowledgements |
| Acknowledgements one-page limit | E17-acknowledgements |
| Author biography | E18-author-biography |
| Author biography required facts | E18-author-biography |
| Headers/footers | E19-header-footer-page-number |
| Page-number restarts | E19-header-footer-page-number |
| PDF export | E20-wps-authority and explicit user-request-only workflow rule. |
