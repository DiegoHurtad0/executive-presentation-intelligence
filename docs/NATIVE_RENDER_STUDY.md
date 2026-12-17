# Native PowerPoint authoring comparison

**Decision, 4 December 2026.** Keep both adapters experimental and deliver their original PPTX packages. LibreOffice can produce the PDF preview. Saving a new PPTX through LibreOffice removed the embedded workbooks from both test decks. The two authors met the same correctness criteria on this fixture. A default production engine is still open pending Microsoft PowerPoint edit-and-save evidence.

[python-pptx deck](../examples/native-study/python-pptx.pptx) · [PptxGenJS deck](../examples/native-study/pptxgenjs.pptx) · [side-by-side render](../examples/native-study/comparison.png) · [machine results](../examples/native-study/results.json)

## Controlled inputs

One compiler validates the campaign manifest, reconciles its ratio operands against the three CSV rows, and emits one [fixture](../examples/native-study/fixture.json) for both adapters. It includes the campaign bar comparison, a USD reconciliation, a Spanish title with a second line, the Phase 1A synthetic experiment, and a qualitative options table. The threshold appears in the chart subtitle and on the value scale. The options are explicitly proposals. The uncertainty example uses an approximate independent-samples Wald interval and makes no equivalence claim. These are fixed research fixtures. Schema v1 still describes only the original horizontal-bar chart type.

Both authors receive the same text, notes, data, geometry, declared Arial sizes and palette A. Both exports use the same macOS machine and LibreOffice 26.8.3.1 (build 082986e0). PDFium rasterized the exported pages. Tests ran with Python 3.13.5, python-pptx 1.0.2, Node 26.5.0, PptxGenJS 4.0.1 and openpyxl 3.1.5. LibreOffice substituted Liberation Sans regular and bold in both PDFs. This is one renderer on one machine.

## Acceptance evidence per five-slide deck

| Check and criterion | python-pptx | PptxGenJS |
|---|---|---|
| Native objects, fonts and geometry | 20 editable text blocks, 5 rectangle rules, 2 charts, 3 native tables, 5 notes | Same counts |
| Placement and sizes | Canvas within 0.001 in per dimension. Six object bounds per slide within 0.01 in. Four text roles matched declared faces and point sizes exactly | Same checks passed |
| Native chart data | Both referenced XLSX packages readable. Series names, category order, numerical caches and referenced worksheet ranges match fixture | Same results. openpyxl uses its default styles for the generated workbooks |
| Analytical values | A 1.25×, C 0.95×, B 0.80×. Total payout and spend both 3,000 USD. Lift +2.00 pp, approximate 95% interval −0.74 to +4.74 pp | Same |
| PDF content and graphics | 71 expected text strings found inside designated regions. Three bars per chart, normalized mark lengths within 0.01 of numerical proportions | Same checks passed |
| Executed edit trial | Replaced chart values, title and notes in a disposable copy using python-pptx. Reopened and verified new content in caches and workbook | Same edit API and checks passed |
| LibreOffice PPTX save | Notes, text, tables, native chart values and series names survived. 0 of 2 original chart workbook relationships survived | Same |
| Raw PPTX size | 57,452 bytes | 193,984 bytes |
| Local generation time | Median 121.0 ms | Median 55.0 ms |

Timing included process startup and one fresh output file for each run. Five alternating-order pairs used the same saved fixture. Python runs took 159.4, 121.0, 117.0, 120.4 and 131.2 ms. Node runs took 218.0, 53.5, 55.1, 54.4 and 55.0 ms. Package compression defaults differ. The figures describe these particular invocations.

## Visual review and corrections

Inspected the ten initial and ten corrected rendered pages side by side. The original JS chart emitted a 150% gap against the 80% specification, and its four-column financial table ended 0.133 in short. Setting the documented chart gap, explicit label weight, and a width array restored the intended proportions. Tests recreate both geometry defects and require the audit to reject them.

The corrected comparisons show aligned direct labels, identical bar ordering, a visible 1.0× tick, and sufficient room for the Spanish and English two-line titles. The main caveat and source stay visible on every page. The two table styles differ: PptxGenJS shows faint cell boundaries and the Python output relies on whitespace. The Python footer rule appears heavier in this renderer. Neither difference obscures a value. Region checks establish text presence, while the side-by-side inspection covers reading order, clipping, and overlap. Physical projection, user comprehension and desktop PowerPoint rendering are untested.

## Reproduce

From the checkout, use a fresh output directory, Python 3.10+, Node/npm and a local LibreOffice executable. Direct Python dependencies are pinned for the native study except for core dependencies inherited from the preview. The npm dependency graph is locked. No font or third-party runtime is bundled.

```sh
python -m venv build/native-venv
build/native-venv/bin/python -m pip install -r experiments/native/requirements.txt
npm ci --prefix experiments/native --ignore-scripts --no-audit
epi_run=$(mktemp -d)
epi_python=build/native-venv/bin/python
"$epi_python" experiments/native/fixture.py "$epi_run/fixture.json"
"$epi_python" experiments/native/render_python.py "$epi_run/fixture.json" "$epi_run/python-pptx.pptx"
node experiments/native/render_js.cjs "$epi_run/fixture.json" "$epi_run/pptxgenjs.pptx"
mkdir "$epi_run/roundtrip"
soffice "-env:UserInstallation=file://$epi_run/lo-profile" --headless --convert-to pdf --outdir "$epi_run" "$epi_run/"*.pptx
soffice "-env:UserInstallation=file://$epi_run/lo-profile" --headless --convert-to pptx --outdir "$epi_run/roundtrip" "$epi_run/"*.pptx
"$epi_python" experiments/native/audit.py "$epi_run" --roundtrip "$epi_run/roundtrip" --png-dir "$epi_run/png"
"$epi_python" -m unittest discover -s experiments/native -p test_native.py -v
```

On the test machine `soffice` was the executable inside the read-only LibreOffice disk image. Its SHA-256 matched the publisher metalink, `66524a2350123ab7dfd48c76be86f3e8e371fb2e2acb606cd0e734e9aa455454`. macOS required normal application permissions for the headless export. Use the original authored files for the next PowerPoint trial. Edit campaign A to 1.15× in a disposable copy through **Edit Data**, edit its title and speaker notes, save, reopen, and compare against the expected modified fixture. Record the app build, embedded workbook, chart cache, actual font, and a PDF export. Microsoft PowerPoint was unavailable in this environment.

## Host startup probes

Codex CLI 0.173.0-alpha.4.1 could start with normal access to its SQLite state. Inside the restricted sandbox its memories database failed to open. The probe creates a temporary project, waits for protocol initialization and uses `skills/list` to verify the exact canonical file path.

The installed Claude Code 1.0.98 started with Node 24.18.0 supplied by the local VS Code Electron executable and a writable temporary Claude config. Node 26 had failed at startup. A separate project-local native Claude Code 2.1.336 then advertised the symlinked skill through SDK initialization with isolated project settings. No model turn ran in either host. Gemini CLI and Copilot remain documentation-only.

```sh
python3 experiments/native/codex_smoke.py
npm install --prefix build/claude-smoke --ignore-scripts --no-audit --no-fund @anthropic-ai/claude-code-darwin-arm64@2.1.336
python3 experiments/native/claude_smoke.py build/claude-smoke/node_modules/@anthropic-ai/claude-code-darwin-arm64/claude
```

## Compatibility regression follow-up, 4 December 2026

Reopened the original packages and their independently saved LibreOffice copies. The updated audit traverses the slide chart ID to a unique, correctly typed internal chart relationship and chart part. It resolves the chart’s externalData ID to a unique internal package relationship and embedded XLSX. The workbook values and chart caches are checked separately against the shared fixture. A missing workbook in an authored presentation fails. An absent workbook in a diagnostic resave is counted to document conversion loss. A broken declared target fails in either mode.

The audit reproduced the saved results exactly. The two originals each retained both workbooks, and the two LibreOffice saves each retained zero. Three deliberately damaged copies exercise a broken slide relationship, a missing workbook target and a missing workbook reference with an intact chart cache. Five existing tests continue to cover cache/workbook disagreement, a programmatic edit and reopen, source values, and rendering defects. Run all eight using `python -m unittest discover -s experiments/native -p 'test_*.py' -v`.

For the outstanding desktop test, compare the two original files on the same Microsoft PowerPoint build. Save copies under distinct names. Use **Edit Data** to replace campaign A’s original value of 1.25 with 1.15, change the title and notes, save, close and reopen. Verify the 1.15× label, bar length, worksheet and chart cache; verify B and C, notes and the unedited slides. Export both copies to PDF, record actual font names and compare the affected slide to the intended edit. Archive the app build, OS, modified fixture, audit and observed differences separately from the authored originals. The local SDK edit trial exercises package semantics; it cannot verify PowerPoint UI behavior.

The two layouts in the [decision benchmarks](../benchmarks/README.md) use the Python adapter for a bounded reference implementation. The controlled engine result above governs production selection.

## Native interval and sensitivity follow-up, 6 December 2026

The [checkout study](../studies/checkout/README.md) exercises both adapters on an editable scatter chart with an embedded workbook and a native sensitivity table. Both engines passed the same PDF-coordinate, original package and SDK edit/reopen checks. The JS implementation accepts a shared X column across sparse series. The Python implementation uses explicit inner-layout XML and removes inherited gridlines. Record these maintenance requirements alongside the original five-slide comparison. Desktop PowerPoint acceptance remains open. In the interval-specific desktop trial, edit the threshold series in the embedded worksheet on a disposable copy, reopen it, inspect the cache and rendered X position, and update the separate text annotation. This additional check complements the existing campaign edit/save/reopen procedure.

## Quantitative v1 follow-up, 6 December 2026

Both adapters consumed the identical validated layout and data for each case. The common acceptance criteria were exact native and PDF text in bounded regions, every editable table cell and all speaker notes, matching Arial family/weight/size, shapes and column widths within 0.002 inches, worksheet/cache agreement on every referenced point, and maximum mark-boundary error of 4.5 px at 1,200 × 675. Worksheet-backed series names are also checked. Inputs, original editable decks, calculation records, proof PDFs and machine reports are indexed in the [quantitative study](../studies/reliability/README.md).

| Identical fixtures per engine | python-pptx | PptxGenJS |
|---|---:|---:|
| Final pages / note bodies | 14 / 14 | 14 / 14 |
| Editable text regions / table cells | 117 / 36 | 117 / 36 |
| Workbook-linked charts | 3 | 3 |
| Max boundary error, checkout | 2.14 px | 2.14 px |
| Max boundary error, district completion / guardrail | 1.79 / 1.92 px | 1.79 / 1.92 px |

The projections have the same readable values and label placements. PptxGenJS exposes pale cell rules where python-pptx leaves an open table body. Neither observation resolves how Office preserves annotations, workbook edits and series on save. A PowerPoint desktop round trip remains the decision gate. Keep the authoring files as originals and export to PDF only for rendering evidence.

The candidate-ingestion iteration retained both native engines and the original comparisons. The analytical adapters receive versioned type and color roles alongside their shared geometry. A separate depot case exercised the Python adapter with a workbook, four notes and a signed three-by-three scenario matrix. The original dual-engine desktop test still governs production selection. [Depot measurements and final artifacts](../studies/ingestion/README.md#depot-release-and-visual-review)
