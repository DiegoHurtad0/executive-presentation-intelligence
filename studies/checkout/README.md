# Checkout investment review

A product investment committee must decide what it can authorize while refunds are immature. The [1,139-word synthetic research packet](source.md) contains ten records spanning experimental design, a conflicting dashboard, contribution assumptions, transportability and rollback risk. The reference answer has seven decision slides and two technical appendix slides. The [case](case.json) contains the decision contract and exact notes. The [ghost deck](ghost-deck.md) records the source-to-claim mapping and disposition of weaker evidence.

| Artifact | python-pptx | PptxGenJS |
|---|---|---|
| Nine-slide reference | [Editable PowerPoint](proofs/reference-python.pptx) · [PDF](proofs/reference-python.pdf) · [slide previews](proofs/slides) | [Editable PowerPoint](proofs/reference-js.pptx) · [PDF](proofs/reference-js.pdf) · [contact sheet](proofs/reference-js.png) |
| Original checkout interval | [PowerPoint](proofs/interval-python.pptx) · [preview](proofs/interval-python.png) | [PowerPoint](proofs/interval-js.pptx) · [preview](proofs/interval-js.png) |
| QA-only outside-threshold control | [PowerPoint](proofs/outside-python.pptx) · [preview](proofs/outside-python.png) | [PowerPoint](proofs/outside-js.pptx) · [preview](proofs/outside-js.png) |

The [controlled prompt trial](evaluation/README.md) compares two separate model-authored drafts on the identical packet. These drafts are evaluation evidence. The reference answer is curated and independently recalculated.

## Exhibit contracts

**Independent-proportions interval.** Supply integer success and assigned-user counts for both arms, the commercial threshold in percentage points, finite axis bounds and record IDs. Each arm must have at least ten successes and ten failures for this scoped approximation. The compiler calculates the revised-minus-current difference and the unpooled SE, then applies 1.96 before rounding for display. Verify independence, estimand, analysis plan and business threshold in the source. The 95% interval denotes uncertainty about the difference. The diamond denotes its estimate. The shorter vertical mark denotes a separately specified business threshold.

The 11.5 × 1.92 inch chart has an explicit inner plotting area and linear X scale. Four named XY series draw the null reference, threshold, interval caps and point. The shared X column and sparse Y runs accommodate the JS adapter’s worksheet representation. Both outputs have a real editable scatter chart and related XLSX. The Y axis provides drawing positions only. Labels are editable PowerPoint text, so changing the data interactively also requires updating the labels. Regenerating from source updates the computed coordinates and labels together. Hand-authored interpretation and notes require renewed source review.

**Monthly contribution sensitivity.** Supply an eligible-user volume, per-order contribution in USD, fixed monthly cost, three distinct lift scenarios in percentage points, two distinct nonnegative incremental refund losses and source IDs. For each cell compute eligible users × lift / 100 × contribution per incremental order − fixed cost − refund loss. The supported finance convention assumes one order per incremental converter and whole-dollar outputs. The 12.03 × 3.07 inch native table has one descriptive and two scenario columns. All six net values retain their sign. State the population, horizon, exclusions and conditional status. This exhibit shows sensitivity to assumptions and does not estimate a probability distribution.

**Fit and attribution.** Both adapters receive the same measured blocks, font sizes, box geometry, table rows and XY geometry. Compilation checks Arial regular and bold with the preview's fit function, rejects out-of-bounds boxes, colliding endpoint labels, missing record references, unsupported scenario dimensions and clipped scales. Reviewers still check the actual PDF after font substitution. Source IDs sit in a consistent footer; the source register resolves them to labeled records. These exhibits use a study input contract that can be supplied via `--case-dir`. General manifest-v1 exhibit integration is a separate engineering step.

## Reproduce

From the repository root, use the existing native-study Python and npm dependencies, Arial regular and bold, Node and a local LibreOffice executable. The commands create fresh original packages and PDF exports.

```sh
epi_run=$(mktemp -d)
epi_python=build/native-venv/bin/python
export EPI_TEST_FONT_DIR='/System/Library/Fonts/Supplemental'
for v in reference interval outside generic skill; do
  "$epi_python" studies/checkout/compile.py "$epi_run/$v.json" --variant "$v" --font-dir "$EPI_TEST_FONT_DIR" || exit 1
  "$epi_python" experiments/native/render_python.py "$epi_run/$v.json" "$epi_run/$v-python.pptx" || exit 1
done
for v in reference interval outside; do
  node experiments/native/render_js.cjs "$epi_run/$v.json" "$epi_run/$v-js.pptx" || exit 1
done
soffice "-env:UserInstallation=file://$epi_run/lo-profile" --headless --convert-to pdf --outdir "$epi_run" "$epi_run/"*.pptx
for ppt in "$epi_run/"*.pptx; do
  epi_fixture=${ppt%-*}.json
  "$epi_python" studies/checkout/check_artifacts.py "$epi_fixture" "$ppt" || exit 1
done
"$epi_python" studies/checkout/verify.py
"$epi_python" -m unittest discover -s studies/checkout -v
"$epi_python" studies/checkout/evaluation/score.py
```

## Verification and visual review

The [audits](qa.json) reopen every published PPTX and PDF. They check exact notes, native text, face and size, bounding boxes, text within its rendered region, all 12 table cells, chart relationships, workbook ranges, sparse caches and pixel extents of each plotted series. Each reference deck passed 86 text regions, nine notes, one chart workbook and 12 table cells. At 1,200 × 675 pixels the largest mark-bound discrepancy was 2.14 px against a 4.5 px allowance for stroke width and rasterization. Moving the threshold outside the interval yielded 1.73 px in both engines. Both scatter charts accepted a changed dataset and preserved it after an SDK save and reopen on a disposable copy.

Draft review exposed a Python-only horizontal grid inherited from the chart template, including a line through each endpoint label. The initial point and threshold also crossed at the same coordinate and obscured the diamond. The final version removes inherited gridlines, shortens the threshold below the diamond, labels the 95% level on the slide, and fits the action title on one line. Pixel and package regressions cover missing marks and reintroduced gridlines. The positive and negative financial cells use signs and aligned headers without relying on color. The JS table retains faint cell borders, while the Python table separates rows by space. Final PDFs for both reference decks and both model drafts were inspected. Comparison drafts share a deliberately fixed text layout.

PowerPoint desktop editing and reader comprehension remain separate gates. LibreOffice exported PDFs without resaving the original packages. The two adapters share calculation and layout code. Python needs explicit scatter-axis XML for plot layout; JS needs a common X column and explicit chart options. These are observed maintenance differences. The current study does not measure long-run cost or establish a production-engine winner.
