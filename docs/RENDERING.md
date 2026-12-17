# Rendering decision and proof

The subsequent [native PowerPoint study](NATIVE_RENDER_STUDY.md) includes two authored decks, rendered pages, package checks and round-trip results.

## Initial preview decision

Use a local Pillow raster proof to test L04 geometry, token roles and text fit against the validated campaign manifest. Keep the manifest independent of the renderer. Defer native renderer selection until PptxGenJS and python-pptx run on the same fixtures. PNG is a proof format. The text, chart and notes must be native PowerPoint objects in the eventual delivery.

The 16:9 1600 × 900 proof applies the canonical margins and typography. It uses one installed regular and bold typeface, up to six nonnegative zero-based horizontal bars, an optional labeled reference, a single material caveat and a synthetic disclosure when required. Overlong lines and absent font files fail explicitly. There is no automatic font fallback or glyph coverage guarantee. Existing output files are preserved. Source locators are never drawn or read.

## Reproduce on macOS

```sh
python -m pip install -r requirements-preview.txt
mkdir -p build/proofs
epi_font_dir='/System/Library/Fonts/Supplemental'
for palette in A E; do
  python scripts/render_preview.py examples/campaign/deck.json campaign-comparison "build/proofs/campaign-$palette.png" \
    --palette "$palette" --font "$epi_font_dir/Arial.ttf" --bold-font "$epi_font_dir/Arial Bold.ttf"
  python scripts/render_preview.py examples/campaign/deck.json campaign-comparison "build/proofs/campaign-$palette-gray.png" \
    --palette "$palette" --font "$epi_font_dir/Arial.ttf" --bold-font "$epi_font_dir/Arial Bold.ttf" --grayscale
done
EPI_TEST_FONT_DIR="$epi_font_dir" python -m unittest discover -s tests -v
```

Use explicit regular and bold font paths for other platforms. Liberation Sans is an SIL Open Font License 1.1 candidate designed for Arial layout compatibility. Its metrics and glyphs still need to be compared in this pipeline. [Liberation Fonts source and license](https://github.com/liberationfonts/liberation-fonts) The standard test run skips the two font-dependent tests when `EPI_TEST_FONT_DIR` is absent. No fonts are redistributed.

## Observations

Four final PowerPoint-sized PNGs were inspected at 1600 × 900. A first pass exposed the break-even line crossing the 0.95× label. The final render clears the background immediately behind the value label, preserving the reference line above and below. The zero baseline, three direct labels, dashed reference, commercial caveat and footer were visible in both palettes and their grayscale variants. The similarity of these two colorways on a single-series chart provides no basis to choose a palette for more complex exhibits.

Tested with macOS Arial, Python 3.13 and Pillow 11.1.0. Native PowerPoint behavior, physical projection, font substitution, complex script glyphs, color-vision deficiencies and multi-series differentiation remain open. The contrast register reproduces screen ratios and does not establish accessibility compliance.

## Original comparison protocol

Use the [same campaign data](../examples/campaign/deck.json), a long bilingual version, an option matrix and an uncertainty exhibit. Compare native chart and editable workbook relationships, text and notes extraction, zero/threshold behavior, identical source footers, geometry, PowerPoint and LibreOffice PDF/PNG renders, overflow, font substitution, cost and resource use. Record package versions and the application used for round-trip edits before making an engine selection. See [the documentary source comparison](../research/phase-1b.md).

## Native decision compositions

The [L01 and L03 contracts](../references/native-layouts.md) and [five-case reproduction guide](../benchmarks/README.md) cover the claim-based native layouts. The guide includes individual presentations, PDFs, previews, evidence and visual QA. Pass a fresh output directory when rebuilding. LibreOffice exports the original to PDF in an isolated profile. Production renderer acceptance follows the [two-engine compatibility study](NATIVE_RENDER_STUDY.md).

## Source-verified analytical presentations

The v1 decision renderer accepts `--engine python` and `--engine js` for a supported quantitative manifest. Both receive an identical compiled fixture. The release checker reparses the original editable objects and independently reconciles the source, calculation artifact, worksheet, cache, speaker notes, table and rendered region. The district and checkout packages provide two paired studies, six trial charts across both engines and 28 final rendered pages. [Commands and artifacts](../studies/reliability/README.md)

## Shared inputs for print and interactive outputs

The depot proof revalidates a frozen candidate before it can reach the analytical PowerPoint adapter, a portrait ReportLab report and an offline HTML dashboard. The three formats share a ledger and design roles. Presentation PDFs continue to be exports of the editable originals. A separate print report uses its own pagination. [Run and audit the proof](../studies/ingestion/README.md#reproduce) · [Architecture and capability matrix](PROJECT_STATE.md)
