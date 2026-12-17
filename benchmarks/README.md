# Research-to-decision benchmarks

Five original synthetic packets each contain three records, a competing interpretation or limitation, and a decision an executive could take. Each reference manifest contains its audience, decision contract, evidence register, metric definitions, action titles and speaker notes. The two-slide reference answers were authored during development. The separate host trial below uses the experiment packet without the reference answer.

| Decision | Source and reference answer | Native and rendered artifacts | Executive reading check |
|---|---|---|---|
| Underwriting model pilot | [Packet](model-review/source.md) · [Manifest](model-review/manifest.json) · [Ghost deck](model-review/proof/ghost-deck.md) | [PowerPoint](model-review/proof/presentation.pptx) · [PDF](model-review/proof/presentation.pdf) · [QA](model-review/proof/qa.json) | 72 versus 64 confirmed among 100 flags each. Missing paired predictions and late subgroup labels limit the inference. Shadow before a live pilot. |
| Advertising allocation | [Packet](commercial/source.md) · [Manifest](commercial/manifest.json) · [Ghost deck](commercial/proof/ghost-deck.md) | [PowerPoint](commercial/proof/presentation.pptx) · [PDF](commercial/proof/presentation.pdf) · [QA](commercial/proof/qa.json) | Retention leads 1.15× to 1.05× on gross attributed payout per dollar. Hold spend pending cost and incrementality evidence. |
| Checkout rollout | [Packet](experiment/source.md) · [Manifest](experiment/manifest.json) · [Ghost deck](experiment/proof/ghost-deck.md) | [PowerPoint](experiment/proof/presentation.pptx) · [PDF](experiment/proof/presentation.pdf) · [QA](experiment/proof/qa.json) | A +2 pp observed difference has an approximate 95% interval from −0.74 to +4.74 pp. Equivalence remains unresolved. Review mature refunds before deciding on another trial. |
| Inference service migration | [Packet](architecture/source.md) · [Manifest](architecture/manifest.json) · [Ghost deck](architecture/proof/ghost-deck.md) | [PowerPoint](architecture/proof/presentation.pptx) · [PDF](architecture/proof/presentation.pdf) · [QA](architecture/proof/qa.json) | Cached replay p95 fell by 60 ms. Shadow first. Cold starts, rollback and peak costs remain open. |
| Regional investment | [Packet](investment/source.md) · [Manifest](investment/manifest.json) · [Ghost deck](investment/proof/ghost-deck.md) | [PowerPoint](investment/proof/presentation.pptx) · [PDF](investment/proof/presentation.pdf) · [QA](investment/proof/qa.json) | Lease rent breaks even at 20,000 orders. The scenarios yield +USD 120,000 and −USD 120,000 before fit-out and working capital. Test paid demand. |

[View all ten rendered slides together](comparison.png). Each proof directory also contains the two individual PDF-derived previews and the expected text boxes in slide inches. The [layout contracts](../references/native-layouts.md) describe the inputs and fit limits.

## Reproduce and review

Install the optional native dependencies using the [study instructions](../docs/NATIVE_RENDER_STUDY.md). Use the checkout root, a local LibreOffice executable and the regular and bold Arial files used for measurement. The fresh output root keeps the delivered originals available for comparison.

```sh
epi_python=build/native-venv/bin/python
epi_run=$(mktemp -d)
epi_fonts='/System/Library/Fonts/Supplemental'
for epi_manifest in benchmarks/*/manifest.json; do
  epi_case=$(basename "$(dirname "$epi_manifest")")
  "$epi_python" scripts/render_decision.py "$epi_manifest" "$epi_run/$epi_case/proof" \
    --font "$epi_fonts/Arial.ttf" --bold-font "$epi_fonts/Arial Bold.ttf" || exit 1
done
"$epi_python" benchmarks/check_outputs.py --artifact-root "$epi_run" --soffice soffice --write-reports
"$epi_python" benchmarks/check_outputs.py
EPI_TEST_FONT_DIR="$epi_fonts" "$epi_python" -m unittest discover -s benchmarks -v
```

The audit matches each evidence passage to its labeled source record, checks notes against the manifest, measures native text bounds within 0.001 inch and extracts the exact normalized text inside each PDF box with 2 pt allowance. The benchmark tests independently recalculate the numerical cases, including the independent-proportions interval and the lease scenarios. Other free-text claims require source review.

## Visual review, 4 December 2026

Three issues appeared in the draft exports. A line ended with a currency code detached from its amount. A fixed source baseline put two-line claims far from their evidence locator. Filled rectangle rules looked too heavy. The compiler now wraps USD and EUR with their amounts, measures claim height and uses a 0.75 pt native line. The first locator correction moved the text but left the claim box extending into the locator. Bounded PDF extraction caught the overlap. The corrected source sits 0.28 inch below the actual claim box.

All ten final pages were inspected together in color and grayscale. One- and two-line titles clear the comparison headings. The claims, decision gates, caveats and source lines remain visible, and each comparison reads in the same order without hue. The 10.5 pt projected-mode source line is intentionally subordinate and small at thumbnail size. The exports named Liberation Sans regular and bold in the PDF font dictionaries for the declared Arial design. Physical projection, other renderers, color-vision user trials and localized boilerplate remain open.

## Executive comprehension evaluation

The artifact audit established that all 15 source records are represented in the registers, all ten notes survived, and all 100 text regions are present. Review of the five decisions against the packets found that each reference answer preserved the principal quantitative comparison, material limitation and proposed gate listed above. These are content outcomes. No independent readers participated, so the effect on comprehension and time to decision is unknown.

For a reader trial, randomize decision-makers to a packet or its PDF for each case, balance case order and format across readers, and give each person each case once. Use the same source evidence and the same time limit in both conditions. Hide the answer key and record completion time. Ask for the action, quantitative comparison with units, material limitation and next decision gate. Award one point per correct element, using the case keys above. Flag a critical error separately for claiming demonstrated profit, equivalence, deployment readiness, guaranteed demand or validated business impact. Have two reviewers score anonymized answers without format labels. Report per-case accuracy, critical errors and time with denominators and uncertainty. Longer source documents and independent readers are the next external-validity tests.

## Controlled host turns

Both hosts received [the same prompt](host-prompt.txt) and the checkout experiment packet. The [harness](host_trial.py) copies the canonical skill, operational references, schema, scripts and unrelated campaign example into a fresh temporary project, without the benchmark answers. The measured output was a JSON manifest. The two-slide reference PPTX above was generated separately.

| Observation | Codex initial | Codex after percentage contract | Claude Code |
|---|---|---|---|
| Invocation and reference use | Explicit request honored. Read the skill, contract, storyline, decision workflow, schema and packet | Same resources read. Also invoked the validator | Native CLI initialized. OAuth session expired before a model answer |
| Artifact | [Five-slide JSON](host-results/codex-initial.json), validates | [Five-slide JSON](host-results/codex-followup.json), validates | Unverified |
| Source fidelity | Record locators matched. Expressed 1,000 users as ten hundreds to calculate the 10% and 12% rates | Used 100/1,000 and 120/1,000 with the new percentage operation | Unverified |
| Decision reasoning | Defers rollout, communicates both interval endpoints, leaves equivalence open and waits for refunds | Same conclusions with separate decision, comparison, interval, equivalence and gate slides | Unverified |

The follow-up independently computed the Wald margin, 2.74119857 pp, before returning the rounded interval. The arithmetic validator can check the final sum and difference. The benchmark oracle tests the margin from the counts. These were two individual, stochastic Codex turns with a deliberate change to the shared contract between them. They do not estimate a model or host success rate. Automatic skill selection, free-form tasks and host-created PowerPoint files remain untested.

To repeat, use a working authenticated CLI and a fresh local output directory. Both hosts receive only synthetic source material. The harness uses the host's ordinary inference connection. Keep raw CLI event streams local. Record command exit, actual file reads, the returned answer and independent validation.

```sh
python3 benchmarks/host_trial.py codex /path/to/codex build/turn-codex-repeat
python3 benchmarks/host_trial.py claude /path/to/claude build/turn-claude-repeat
build/native-venv/bin/python scripts/validate_deck.py build/turn-claude-repeat/answer.txt
```
