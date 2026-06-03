# Sample Comparison

Run this before selecting the default formatting strategy for a new thesis draft family.

## Sample Scope

Use two samples from the real draft:

- Front matter sample: cover/statement/abstract/table-of-contents area, or the closest available equivalent.
- Chapter 1 sample: the first chapter heading plus representative paragraphs, headings, figures, tables, equations, or notes if present.

Do not edit the original draft. Create temporary working copies in the output directory.

## Approach A: Template-Base Migration

Create a new working document from the template source, then migrate the sample content into the template structure.

Judge:

- Whether the output visually follows the school template in WPS.
- Whether headings, body text, page setup, headers/footers, and page numbers are stable.
- Whether tables, figures, equations, and notes survive migration.
- Whether content order is preserved.

## Approach B: Source-Copy Styling

Create a copy of the draft sample, then apply template-equivalent styles and layout rules to that copy.

Judge:

- Whether original content, order, and embedded objects are preserved.
- Whether visual formatting approaches the template closely enough.
- Whether WPS opens the result without layout damage.
- Whether remaining differences can be fixed automatically.

## Decision Rule

Recommend the approach with the best balance of:

- Content preservation.
- Visual match to the DOC template and PDF reference as rendered in WPS.
- Stable WPS opening and field refresh.
- Minimal manual confirmation.

If both approaches are close visually in WPS, prefer source-copy styling because it usually has lower content-loss risk. If the draft structure is severely inconsistent or missing key template sections, prefer template-base migration for the affected front matter only and source-copy styling for the main text.

## Required Report Section

Record:

- Sample source path.
- Temporary sample output paths.
- Approach A result.
- Approach B result.
- WPS verification evidence and any non-WPS diagnostics clearly labeled.
- Recommended default strategy.
- Any item that still requires user-supplied real content.
