# Project state

**6 December 2026 · 0.1.0 functional preview.** The candidate-ingestion iteration began at local `2ea1e8b` with four existing commits ahead of the remote-tracking branch. The verified implementation and evidence are in local commit `0ea2e8b`. A source-reviewed candidate can now reach an editable presentation, a separately composed report and an offline dashboard. On the depot case, 2/2 schema-constrained Codex replies passed first assessment. Across all treatments and packets the result was 2/16 first-pass and 3/16 after one bounded pass. Thirteen remain held for review. [Evaluation and artifacts](../studies/ingestion/README.md) · [Earlier quantitative releases](../studies/reliability/README.md)

## Capability matrix

| Capability | Implemented and verified | Boundary or next evidence |
|---|---|---|
| Candidate ingestion and release | Frozen drafts enter an artifact-independent claim assessment with original IDs/text, reviewed source, numerical checks, materiality and recorded corrections. Tested on checkout, district and depot. | Two supported draft envelopes, two analysis families and explicit dossier policies. Legacy free prose often needs a reviewer. |
| Diagnosis and false alarms | 43/44 targeted historical defects specifically detected. 15/22 known visible financial cells credited. Structural negative controls fail closed. | Seven valid cells were undercredited. A proportion-scale SE in a prose formula missed the specific numerical diagnosis. |
| Constrained host generation | Two genuine registry + output-schema replies passed with no corrections. All 14 replies from other treatments failed first assessment. A corrected typed reply also cleared release. | One depot dataset for the constrained intervention. Exact approved clauses and reference choices were supplied. Open-ended strategy and reader efficacy remain unmeasured. |
| Independent print and dashboard | One four-slide native deck, two-page A4 report, responsive HTML with nine tested states, source disclosure and verified marks, cells and risk language. A common receipt identifies the raw candidate. | Dossier-specific composition and palette A. Native PDF tagging, assistive technology, additional browsers and generalized report/dashboard rendering remain open. |
| Universal design contract | Version 1.1.0 tokens resolve six palettes to Python/JSON and CSS, with data roles, hierarchy and accessibility guidance. Analytical slide builders and the depot outputs consume the contract. | Actual three-medium visual validation is limited to Executive Blue. React, Streamlit, Plotly, Matplotlib, DOCX and BI integration are documented design routes. |
| Research-to-decision workflow | One canonical skill routes audience, decision authority, competing explanations, evidence ranking, BLUF, SCQA, ghost deck, title and uncertainty review. Five synthetic reference cases and two explicit Codex invocations exercised parts of this workflow. | The host selects and interprets evidence. No deterministic extraction or independent reader efficacy result. |
| Manifest and numerical QA | Additive named analyses, operand-level citations, visible claim bindings, canonical notes, independent rational/decimal reconciliation, copy and directional review, and exact scenario coverage. Legacy numerical and two-section composition checks still pass. | Source extraction and substantive approval require review. Current integration expects the documented R-section packet format and an explicit reviewed extraction. |
| Design system | All 83 contrast rows and active roles pass. Color and grayscale review for the new A and E examples. | Six palettes specified. Actual projection, color-vision user tests and full multilingual layout coverage pending. |
| L01 executive recommendation and L03 comparison | Reusable editable native compositions implemented, rendered and validated on all five cases. 8:4 decision layout and 6:6 paired evidence layout. | These implementations support bounded text, two sections and English furniture. Native financial waterfall and small-multiples families remain open. |
| Independent-proportions interval | Normal v1 route for fixed-horizon independent binary outcomes. Unequal arms, full denominators, SE, endpoints, zero, commercial/operating threshold and workbook-backed XY data verified in both engines. | Sparse, clustered, sequential and equivalence methods require separate support. Desktop editing remains open. |
| Contribution sensitivity matrix | Row-level placement, complete Cartesian product, independent net calculation and editable cells in both engines. Verified 3 × 2 and 4 × 3 cases, including a separate appendix. | One month in USD with constant volume, unit contribution, additive fixed cost and scenario loss. |
| Long-form evidence and controlled comparison | Checkout and an independent 1,306-word district packet with two overlapping trial outcomes, conflicting measures, invoice allocation and capacity limits. Nine actual Codex turns, six raw first-turn paired artifacts, two curated quantitative releases in both engines. | No first-pass draft cleared quantitative review. No independent human trial yet. |
| L04 hero chart | Campaign PNG renderer validated. Editable native chart examples from both fixed-fixture adapters, tested in PDF. | Reusable manifest-to-native hero-chart adapter pending. |
| L09 option matrix | Fixed native table in both adapters, rendered and inspected. | A general option-matrix contract-to-native adapter remains open. |
| L02 and L05–L08, L10–L14 | Bounded editable L02 evidence rows in the quantitative profile. Remaining families have design guidance. | General layout coverage beyond the tested profiles remains open. |
| Native compatibility | Identical five-slide study fixtures for both engines. Charts, embedded workbooks, tables, editable text and shapes, notes, typography, geometry, source attribution and PDF marks checked. | LibreOffice PPTX resave removed four of four workbooks across the two decks. Microsoft PowerPoint acceptance remains pending. |
| Host behavior | Canonical skill discovery in Claude Code and Codex. Codex completed nine historical and seven depot turns. Frozen prompt replay supports both CLIs. | Claude CLI starts; ordinary account context reported logged out on 6 December. Authenticated Claude generation and automatic activation remain open. |

## Architecture decisions

1. Keep reasoning with the host and make its decisions inspectable in the manifest. Link the recommendation, ask, proof, caveat and next gate to explicit records. Composition is optional so the original campaign and host-written v1 documents continue to validate.
2. Use the Python adapter for the two text compositions because identical package and PDF tests already exercised its native primitives. This bounded experiment extends layout coverage. The shared fixture, original authoring packages and desktop edit criteria continue to govern the engine comparison.
3. Treat native PPTX as the editable original and PDF as its rendering evidence. Keep LibreOffice saves diagnostic. When checking charts, inspect the entire slide-to-chart-to-workbook relationship chain and reconcile the actual referenced cells with the cache.
4. Keep benchmark oracles independent of generation. The five curated source packets have explicit expected values, source passages, geometry checks and review questions. Host responses are separate artifacts. Comparative reader scores require a controlled reader study.

5. Keep the new analytical inputs and computed exhibit geometry shared between adapters. Retain workbook-backed native data for the interval and an editable native table for the six sensitivity outcomes. The original study format is retained as a historical comparator. The later additive v1 route is described below. The controlled prompt comparison uses a single downstream layout so differences in the numbers and narrative can be attributed to the sampled answers.

6. Use separately reviewed source operands, a high-precision ledger and a second count-based implementation before compiling the presentation. A regression digest protects the reviewed narrative. A numeric classification gate reopens editorial review if effect direction, interval/threshold position or scenario sign changes.
7. Evaluate first-pass host outputs separately from deterministic binding repair and editorially adapted releases. Preserve exact prompts, raw answers, original editable packages, PDF evidence and the analytical packet. Reserve reader and PowerPoint desktop conclusions for their own protocols.

8. Put source, computations, materiality and candidate verification before artifact construction. Keep independently reviewed record inputs as an explicit trust boundary. A fixed vocabulary constrains what the host can emit. Verify reference/value pairing, evidence, coverage, and meaning after parsing. Use a digest-bound raw candidate again at release time.
9. Keep one canonical token file and one skill. Medium-specific layout, print flow and interaction code use resolved roles and the shared ledger. Continue to support both original PPTX engines and carry forward their original desktop acceptance gate.

## Architectural coupling and current verification

| Boundary | Reusable today | Coupling that remains |
|---|---|---|
| Source and calculations | `quantitative.py`, `verified_records.py` and `claim_contract.py` compute and check records without a PPTX runtime. Trial count-based checks and monthly scenarios have reproducible independent oracles. | The analysis JSON definition and shared rounding helper still reside with the v1 presentation schema/validator. The R-section packet convention and explicit reviewed inputs are required. |
| Candidate and strategy | `candidate_claims.py` retains original claims, locations, provenance, interpretations, material risks and correction decisions. The same policy governs every medium. | The legacy importer knows the historical slide-array shape. Exact semantic clauses and planned exclusions are manually selected; arbitrary prose is reviewable. |
| Design and composition | `design_theme.py` resolves semantic roles and exports CSS or JSON with no rendering dependency. The approved claim set drives the depot report, dashboard and slides. | `analytical_layout.py` owns inches, text boxes and PowerPoint fit. `report.py` owns page coordinates and type registration. The HTML owns controls and responsive layout. Historical compiled fixtures retain fallback styles. |
| Serialization and QA | Canonical units, independent values and risk wording can be compared in any artifact. The depot build stages every format before publishing a fresh local output directory. | python-pptx and PptxGenJS own OOXML, editable objects and notes. LibreOffice supplies slide PDF evidence. ReportLab and a browser are only needed for the depot PDF and interactive QA paths. Desktop editing, reader studies and screen-reader performance require separate tests. |

The 54 earlier tests and 12 ingestion tests passed with Arial enabled. The latter include unit mismatches, changed population/decision rule, threshold equality, material downside omission, unknown sources, schema-valid semantic substitutions and source tampering. Reassessing all 16 frozen replies reproduces the evaluation and correction logs. All nine historical response digests, seven depot prompt digests, the original comparison scores, legacy package audits, campaign and host manifests, portable skill links and 83 contrast records were checked again. The depot slide audit measured 1.97 pixels of plot deviation against the 4.5-pixel tolerance. Report and dashboard reproduced the complete three-by-three grid. The slide and report contact sheets from the corrected and zero-correction candidates matched pixel for pixel. [Reproduction and visual review](../studies/ingestion/README.md) · [Format routing](../references/artifact-design.md)

## Quantitative iteration verification

All 54 tests passed with Arial enabled and no skips: 20 core, eight native, eight short-benchmark, ten historical checkout and eight quantitative-release tests. The latter include 80 seeded unequal-arm cases, direct corruption of OOXML and an embedded workbook, a fractional-dollar rounding boundary, linked-quantity errors, changed conclusions and propagation into both authored formats. Four new release PPTX/PDF pairs passed on 28 pages. The six first-turn drafts also passed text-fidelity audits on 48 pages. The prior checkout verifier, both original prompt scores, short benchmark outputs, host manifests, campaign, skill validator and all 83 palette records passed again.

The checkout release gives SE 1.3986 pp and a 95% interval of −0.74 to +4.74 pp. All six financial scenarios appear in the body. The district release keeps all nine main outcomes and three positive appendix outcomes, including the net amount per eligible request required by Finance. Its primary +3.00 pp and guardrail +2.31 pp each have intervals that include their respective investigation thresholds. All nine model turns had a release defect, including arithmetic, absent outcomes, invalid bindings or a false threshold interpretation. The first-turn and repeat results are available in the [evaluation record](../studies/reliability/evaluation/README.md). [Full release commands](../studies/reliability/README.md#reproduce)

## Advanced iteration verification

In the existing native environment, run the commands below after setting the Arial font directory as in the baseline instructions. Ten advanced tests passed, including a disposable XY edit on both authored files, missing references and denominators, interval endpoints, finance scenarios, actual mark detection and layout overflow. The 20 core, eight native and eight short-benchmark tests also passed. The audit verified eight PPTX/PDF pairs spanning 38 pages. Each reference deck passed 86 text-region and 12 table-cell checks. The inside/outside interval cases stayed within 2.14 pixels at 1,200 × 675. [Per-deck QA](../studies/checkout/qa.json)

```sh
build/native-venv/bin/python -m unittest discover -s studies/checkout -v
build/native-venv/bin/python studies/checkout/verify.py
build/native-venv/bin/python studies/checkout/evaluation/score.py
```

The recorded prompt study used identical source, model, audience and renderer. Both arms preserved raw denominators. The generic answer gave the wrong CI. The skill-guided answer gave correctly rounded endpoints and an incorrect intermediate SE. Neither passed quantitative release review. [Review, scoring keys and authenticated Claude rerun](../studies/checkout/evaluation/README.md)

## December 4 verification history

Run from the repository root. Install optional dependencies as described in the [native study](NATIVE_RENDER_STUDY.md). Set the font directory to the location of Arial regular and bold. The two font-dependent core tests and two benchmark tests skip when the environment variable is absent. The native audit command below uses the locally retained diagnostic resaves. The native study gives the command for generating new diagnostic copies on another machine.

```sh
export EPI_TEST_FONT_DIR='/System/Library/Fonts/Supplemental'
epi_python=build/native-venv/bin/python
"$epi_python" -m unittest discover -s tests -v
"$epi_python" -m unittest discover -s experiments/native -p 'test_*.py' -v
"$epi_python" -m unittest discover -s benchmarks -v
"$epi_python" benchmarks/check_outputs.py
"$epi_python" experiments/native/audit.py examples/native-study --roundtrip build/native-roundtrip
"$epi_python" scripts/validate_skill.py
"$epi_python" scripts/validate_deck.py examples/campaign/deck.json
"$epi_python" scripts/validate_deck.py benchmarks/host-results/codex-initial.json
"$epi_python" scripts/validate_deck.py benchmarks/host-results/codex-followup.json
python3 validate_palette.py --check-baseline
git diff --check
```

Recorded 20 core, eight native study and eight decision benchmark tests passing, zero skips. The standalone palette check reproduced 83 rows, both host JSON files and the original campaign validated, and the portable skill and Codex skill-creator validators passed. Original native audit output matched the checkpoint results byte-for-byte including LibreOffice round trips. Final benchmark artifact audit matched 15 evidence records, ten notes and 100 editable text regions against actual PDFs. All ten final slides received color and grayscale inspection. See [artifacts, corrections and reader protocol](../benchmarks/README.md), [compatibility findings](NATIVE_RENDER_STUDY.md) and [research additions](../research/phase-1b.md).

## Exact resume point

1. Freeze the constrained registry treatment before applying it to a new packet. Start with the dual-endpoint district source and two separate trial identifiers. Use `studies/ingestion/registry_prompt.py --case holdout` and its `--schema` variant to freeze the district registry, then run independent repeats and score first-pass, repaired and semantic-review outcomes. Include a wrong threshold relation and swapped outcome reference as schema-valid negative controls. Keep the depot results as a fixed baseline.
2. Improve the legacy importer against the seven undercredited cells and one missed SE recorded in [the field-level diagnostic probes](../studies/ingestion/diagnostics.json). Start with checkout B's square-root formula and district B's optimistic row. Require an identifiable unit, arm and loss coordinate. Add unrelated-amount, ambiguous-order and negation controls before crediting a newly recognized construction.
3. For host acceptance, restore a normal authenticated Claude Code session and run the three archived treatments on both packets using the [frozen replay harness](../studies/reliability/evaluation/README.md#reproduction-and-host-status). Record the model ID, first-pass outcome and repair separately.
4. On Microsoft PowerPoint desktop, edit a referenced cell on disposable copies from both original native engines. Save, reopen and inspect workbook, cache, notes, marks and annotations using the [engine protocol](NATIVE_RENDER_STUDY.md). Production selection remains provisional.
5. Run the [counterbalanced reader protocol](../studies/reliability/evaluation/reader-protocol.md) with independent readers. Track first correct decision, uncertainty, downside recall, time and confidence calibration. Phase 1B remains open.
