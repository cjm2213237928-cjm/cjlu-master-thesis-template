# WPS Handling

Use WPS as the visual authority and field-refresh tool, not as the default bulk formatting engine.

All final visual judgments must be based on WPS. Do not use LibreOffice, Quick Look, Word, or another renderer as the final authority for thesis layout because their pagination and field rendering can differ from WPS.

## Use WPS For

- Opening the generated `.docx` to verify visible layout.
- Refreshing table-of-contents fields.
- Refreshing page fields, cross-reference fields, and checking that front-matter Roman numbering and main-text Arabic numbering remain correct.
- Repairing visible field errors such as undefined bookmarks, missing style text, broken TOC entries, and caption/cross-reference update failures.
- Generating or refreshing figure/table lists when the document uses WPS/Word caption fields.
- Confirming whether large figures or tables cross pages and whether explicit `续` labels are required.
- Confirming whether figures/tables remain close to first mention, whether figure/caption/table blocks stay together, and whether acknowledgements fit the template one-page expectation.
- Exporting PDF when the user explicitly asks for PDF output.
- Checking whether template-derived formatting survives in the actual editor the user uses.

## Avoid WPS For

- Bulk manual formatting through UI clicks.
- Repeated style application that can be done programmatically.
- Any step that depends on fragile window positions unless the user explicitly accepts UI automation.

## Operating Rules

- Keep the original draft closed or untouched.
- Open only generated working/output copies.
- After WPS refresh/export, save as a new output file when possible.
- Document every WPS action in the Markdown report.
- Capture at least one cover/front-page screenshot and one body table-page screenshot for final checks when feasible.
- Use the generated `*_WPS终检清单_*.md` as the operating checklist. Check items off only after WPS visual confirmation.
- If a non-WPS renderer was used for technical diagnostics, label that evidence as non-authoritative.

## If WPS Automation Is Unavailable

Continue with programmatic `.docx` output and mark WPS visual verification as pending in the report. Do not claim that visual QA passed until the document is opened or exported through WPS.
