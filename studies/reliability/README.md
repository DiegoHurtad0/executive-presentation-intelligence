# Quantitative release study

A source owner can revise an operand once and regenerate every supported numerical claim. The two reference presentations below use the normal v1 renderer. Both contain original editable PowerPoint text, tables, interval series, embedded Excel data and speaker notes. The proof PDFs were exported directly from the originals.

| Decision | python-pptx | PptxGenJS | Inputs |
|---|---|---|---|
| Retain checkout while refunds mature · 6 slides | [PowerPoint](checkout/python/presentation.pptx) · [PDF](checkout/python/presentation.pdf) · [QA](checkout/python/qa.json) | [PowerPoint](checkout/js/presentation.pptx) · [PDF](checkout/js/presentation.pdf) · [QA](checkout/js/qa.json) | [Source packet](../checkout/source.md) · [manifest](checkout/manifest.json) · [reviewed extraction](checkout/reviewed-inputs.json) |
| Hold district expansion while misrouting and rework are investigated · 8 slides | [PowerPoint](holdout/python/presentation.pptx) · [PDF](holdout/python/presentation.pdf) · [QA](holdout/python/qa.json) | [PowerPoint](holdout/js/presentation.pptx) · [PDF](holdout/js/presentation.pdf) · [QA](holdout/js/qa.json) | [Source packet](holdout/source.md) · [manifest](holdout/manifest.json) · [reviewed extraction](holdout/reviewed-inputs.json) |

## Calculation and release path

1. Transcribe each operand against a named source record. Record the metric, assignment population, period, count unit, assumptions, method, limitations, threshold role and operand-to-evidence links. The review file records the original packet digest, complete approved analyses, section locators, directional interpretation and the digest of reviewed wording and bindings. The sample packets use unique Markdown R headings. Source contents are supplied explicitly by the caller.
2. Validate the additive v1 fields against the schema and existing evidence, claim and causal-status rules. Compute each analysis with decimal arithmetic at 50 significant digits. Preserve its operands and pre-display result string in the adjacent calculation artifact. Display half away from zero. Counts use whole units, arm rates/effects/endpoints/thresholds use two decimals, SE four, net contribution whole USD, unit contribution and net USD per eligible unit two decimals.
3. Independently reconstruct the trial using rational arm rates and the binomial variance in count form. Reconcile its floating square root to the decimal calculation. Recompute financial values using fractions and verify rendered numbers and signs with separate integer rounding. Verify effect direction, zero and threshold position, and each scenario's sign against the reviewed interpretation. A changed conclusion stops generation for editorial reconsideration.
4. Bind each explicit quantity with a reference such as `{{trial.se}}`. A slide can use only its linked claims' analyses. The same ledger supplies note text, titles, method rows, chart coordinates and sensitivity cells. Worksheet coordinates include helper points to draw a diamond and multiple line segments. The ledger preserves the underlying estimand unambiguously. Each interval slide also receives a computed sentence describing where its interval lies relative to its threshold.
5. Compile the declared storyline into a shared editable layout. The scoped analytical profile supports projected English, palette A, Arial, L02 evidence rows and L04 interval or sensitivity exhibits. Legacy callers can continue to use the previous v1 metric and composition profiles. Generate to a fresh local directory. A failed authoring step cannot publish a partial directory.
6. Audit the original package, the actual renderer's PDF and the adjacent calculation artifact against the reviewed input. Trace slide, chart and workbook relationships, referenced cells, cached points, editable shapes, notes, fonts, table dimensions and text boxes. Require matching PDF text in each expected region, native positions within 0.002 inches, and color-mark extrema within 4.5 pixels at 1,200 × 675. Inspect the resulting pages for legibility and narrative quality. Checking a presentation after a workbook edit requires updating its separately editable annotations too.

Arithmetic verification tests the specified operations. Statistical validity additionally depends on assignment, ascertainment and the prespecified design. Semantic validity depends on matching evidence, units and decision language. The copy digest detects drift from an explicitly reviewed version, including a SE bound to the wrong field. It cannot certify new prose, the truth of the input record or a reviewer who changes both the operand and its reference incorrectly. Maintain independent source and editorial review for a new study.

## Results

| Quantity | Checkout conversion | District completion | District misrouting |
|---|---:|---:|---:|
| Control successes / assigned | 100 / 1,000 | 150 / 1,500 | 45 / 1,500 |
| Treatment successes / assigned | 120 / 1,000 | 208 / 1,600 | 85 / 1,600 |
| Difference in percentage points | +2.00 | +3.00 | +2.31 |
| Standard error in percentage points | 1.3986 | 1.1432 | 0.7130 |
| Two-sided 95% interval in percentage points | [−0.74, +4.74] | [+0.76, +5.24] | [+0.91, +3.71] |
| Investigation threshold | +2.00 commercial | +4.00 commercial | +1.00 operating |

Use the difference in treatment and control proportions, multiplied by 100. The unpooled standard error is 100 times the square root of the sum of each arm's p(1−p)/n. Form the endpoints with 1.96 and round only for display. The profile requires reconciled assigned totals and at least ten events and ten non-events per arm, and assumes independent units and fixed-horizon inference. Counts alone cannot diagnose spillovers or prove independence. The holdout outcomes can overlap in the same request. Each estimate has a marginal interval. No joint success rule, equivalence test, proof of safe rollout or network-wide causal claim follows.

For one eligible month, net USD equals volume × assumed lift in pp ÷ 100 × unit contribution − incremental fixed cost − scenario loss. Every distinct dimension combination has a stable value ID and declared placement. A row may be deferred or excluded with a recorded reason only when it has positive outcomes throughout and lift is nonzero. The review locks the complete expected domain and placements. All required main/appendix exhibits must appear exactly once. The checkout grid has six main outcomes. At zero lift the losses are USD 6,000 and 15,000. The district grid has nine main outcomes and three positive optimistic cases in the appendix. The largest modeled loss is USD 28,000, or USD 0.70 per eligible request. At the observed lift the modeled contribution ranges from USD 0.05 to USD 0.45 per eligible request as rework cost varies. No scenario was excluded in either release. [Checkout ledger](checkout/python/calculations.json) · [District ledger](holdout/python/calculations.json)

## Reproduce

The recorded run used python-pptx 1.0.2, PptxGenJS 4.0.1, LibreOffice 26.8.3.1, PDFium wrapper 4.30.0, openpyxl 3.1.5 and Pillow 11.1.0.

Run from the repository root after installing the [native study dependencies](../../docs/NATIVE_RENDER_STUDY.md). Substitute installed Arial files and a local LibreOffice binary. Repeat with `--engine js` and a fresh output path for PptxGenJS. For checkout, substitute its manifest directory and the original `studies/checkout/source.md`. The audit reads the calculation artifact next to the PowerPoint.

```sh
epi_python=build/native-venv/bin/python
epi_case=studies/reliability/holdout
epi_out=build/holdout-replay-python
epi_fonts='/System/Library/Fonts/Supplemental'
"$epi_python" scripts/render_decision.py "$epi_case/manifest.json" "$epi_out" \
  --engine python --font "$epi_fonts/Arial.ttf" --bold-font "$epi_fonts/Arial Bold.ttf" \
  --ledger "$epi_case/reviewed-inputs.json" --packet "$epi_case/source.md"
soffice --headless --convert-to pdf --outdir "$epi_out" "$epi_out/presentation.pptx"
"$epi_python" scripts/quantitative_release.py "$epi_case/manifest.json" \
  --ledger "$epi_case/reviewed-inputs.json" --packet "$epi_case/source.md" \
  audit "$epi_out/presentation.pptx" "$epi_out/presentation.pdf"
"$epi_python" -m unittest discover -s studies/reliability -v
"$epi_python" studies/reliability/evaluation/score.py
```

The new regression suite checks both authored packages per case, 80 seeded unequal-arm trials, reversed treatment direction, sparse cells, positive/negative rounding ties and source updates that change the decision wording. Mutations cover notes with a correct chart, wrong table cells under a correct title, altered workbook or chart cache, stale results, incorrect precision or units, missing denominators, missing scenarios and claims carrying unsupported causal status. [Tests](test_quantitative.py) · [Root causes](ROOT_CAUSE.md) · [Controlled model results](evaluation/README.md) · [Reader protocol](evaluation/reader-protocol.md)
