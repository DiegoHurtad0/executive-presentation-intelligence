# From a raw candidate to a release decision

Two of 16 frozen Codex replies passed on first assessment. Three passed after at most one deterministic correction pass. Thirteen need review. No genuine reply was structurally rejected. The successful first-pass replies used the same reviewed depot field registry, approved qualitative sentences and a host-enforced output schema. The other first-pass treatments scored 0/14. These are repeated observations on three synthetic dossiers, with changes to the interface between treatments. They do not estimate a general model success rate.

| Frozen treatment | Replies | First pass | After correction | What was exercised |
|---|---:|---:|---:|---|
| Checkout and district A/B/C, including district repeats | 9 | 0 | 0 | Retrospective replay of nine unchanged slide drafts. Free wording and unresolved material evidence remain reviewable. |
| Depot free slide draft | 1 | 0 | 0 | Correct rounded direction, interval and all nine scenario cells. No SE. Free-form assertions require source review. |
| Depot typed numeric values | 2 | 0 | 1 | The first reply supplied correct values at its precision. The repeat used proportion-scale literals in pp fields and wrote USD −1,200 for a USD +800 result. |
| Depot registry, ordinary text output | 2 | 0 | 0 | Both responses chose the right two interval relations and included nine correct financial results. They embedded literals, prose or equations in numeric fields. All 19 numeric fields in each remained unresolved as typed claims. |
| **Same registry prompt, Codex output schema** | **2** | **2** | **2** | Both selected the correct references, source records, locations and closed-interval interpretations. Neither used a correction pass. |

The [results](results.json) give every sample's draft digest, initial diagnoses, absent or unmapped references, correction path and before/after values, final defects and termination state. The [historical field controls](diagnostics.json) score individual diagnoses against the prior independent editorial annotations. Full per-claim reports regenerate with the commands below. The [depot packet](depot/source.md), [reviewed extraction](depot/reviewed-inputs.json) and [qualifier and exclusion policies](policies/) are the trust inputs. Candidate models did not create the approved extraction or independently approve the editorial policy.

## What failed, and where

| Historical draft | Source-level finding | New diagnostic or remaining limitation |
|---|---|---|
| Checkout generic | Correct counts and endpoints at one decimal, wrong SE of 1.38 pp. | Specific SE contradiction. Downstream formatting previously reproduced it faithfully. |
| Checkout previous | Notes substitute SE 0.01185 in proportions, conflicting with the visible interval. Two financial outcomes appear only in notes. | Conflicting endpoints detected. The parser misses the SE attached to a square-root expression and undercredits four visible cells whose loss coordinates are implicit. |
| Checkout verified | Ten bindings used the extra `analysis.` namespace. | A known suffix identifies each reference. Literal binding repair leaves narrative review outstanding. |
| District generic | A title claims +4 pp for a +3 pp estimate. Both intervals are wrong. Two zero-lift losses and the optimistic row are absent. | Effect, endpoints, absent SEs and missing scenario fields flagged. |
| District previous | Guardrail lower bound +0.92 pp instead of +0.91 pp. All 12 financial outcomes are visible. | Lower bound flagged. Three optimistic outcomes rely on prose ordering the parser does not credit. |
| District verified | The primary CI reaches +5.24 pp. The notes say it lies below the +4 pp threshold. Appendix promised, optimistic outcomes only in notes. | The specific contradiction remains attached to the original sentence at `/1/notes`. Invalid tokens and insufficient placement also surface. |
| District generic repeat | Both intervals wrong, both SEs absent, no optimistic row. | Independent values expose both endpoint errors and incomplete coverage. |
| District previous repeat | Primary interval wrong, guardrail endpoints support the stated one-decimal rounding. Both SEs and all optimistic outcomes absent. | Primary endpoints flagged. No guardrail arithmetic contradiction at the stated precision. |
| District verified repeat | Seventeen malformed tokens, both SEs and all three optimistic outcomes missing. | The first report identifies the five required fields. The pass supplies them and repairs tokens by claim. Unmapped slide and note text still requires review. |

Across 44 selected known-defect probes, 43 received the specific expected diagnosis. A generic review flag earns no credit. Across 22 known visible-cell controls, 15 received credit and seven were incorrectly reported as absent or unmapped. Counts are per field or reference-family probe and several refer to the same slide. All nine historical outputs had independent release defects. The clean typed control passes with zero attempts. In the two new registry-only runs, prose-wrapped correct numbers still triggered conservative holds. These are identifiable costs of the importer. The presence of “missing” alone cannot establish that an author omitted a fact. [Prior annotated evaluation](../reliability/evaluation/README.md) · [Probe definitions](probe_diagnostics.py)

The historical slide schema allowed evidence-linked prose with unverified arithmetic. The package checker could prove the slide matched the draft while reproducing a wrong SE. Operand extraction is reviewed separately: the known historical count-based errors above arose despite the relevant data being present. Missing source passages, bad operand attribution, unsupported assertions, statistical misinterpretation and inaccurate displays have different gates. The software cannot independently establish that a human correctly transcribed source prose when both the extracted numbers and their review are wrong.

The first typed prompt also introduced two software-side problems. Its `net.lift_LEVEL_loss_USD` shorthand invited a literal suffix and it asked for only the threshold relationship. Both replies used the suffix. After observing the first, the correction pass accepted it only for an existing scenario key. Its 26 actions comprised nine identifier normalizations, 16 numeric display replacements and one supplied relation to zero. The same prompt was replayed without feedback. The second reply's sign and decision-rule changes block release. Replaying an artifact with a post-hoc repair is distinct from prospective first-pass acceptance.

The next registry was generated directly from the contract. The ordinary and constrained arms shared identical prompt bytes, host, model and reasoning setting. The added schema limited field names and the vocabulary of text values. It allowed wrong pairings, wrong source IDs, wrong interpretations, missing fields and misplaced risks. Mutation tests confirm that schema-valid defects still fail the independent gate. Both constrained turns selected the correct answers. This measures a model's selection within reviewed content. It does not test independent source extraction, open-ended strategic writing or model arithmetic. The prompts and raw replies for all seven new turns are in [depot](depot/). No random seed or provider build fingerprint was available.

## Candidate and correction contract

1. Verify the packet SHA-256 and complete R-record inventory against a separately reviewed extraction. Validate named analyses, operand locators, assignment totals, normal-approximation prerequisites and coverage. Recompute the ledger and reconcile it through independent count-based and rational arithmetic. Each qualitative requirement must be present in its named source passage.
2. Ingest either the historical slide array or a `{"claims":[...]}` envelope. Each typed assertion has exactly `ref`, `text`, `location` and `evidence`. Decisions, claims, notes and table row bodies from a slide draft retain original text and JSON path. The [assessment schema](../../assets/schemas/candidate-v1.schema.json) records requirements, evidence, calculation references, exact coverage, exclusions, both assessments and every correction.
3. Classify source, location, quantity, interpretation and semantic problems separately. A numerical field accepts a canonical token or display. Supported literal units must agree with the field. Model-supplied status has no authority. Qualitative text is verified only against an approved, source-linked clause. Sentence forms outside the limited grammars stay visible to a reviewer. Invalid envelopes or invalid trusted inputs terminate with a rejection.
4. Run at most one correction pass. Normalize an unambiguous binding, correct a typed literal from the oracle, or supply a required value or computed interval relation. Keep original text, ID, placement and correction trace. A change in sign, threshold attainment, population, confidence rule, decision threshold or previously unrepresented nonpositive scenario opens semantic review. A wrong explicit interpretation or changed qualifier remains attached to the original assertion. Conflicting units stay unresolved. Independent source review is necessary for changes to stakeholder approval, causation, unmeasured cost or material risk.
5. Revalidate all claims and coverage. No open finding permits release, including findings attached to numbers that were mechanically corrected. The delivered proof re-reads the original raw file and verifies its final assessment at build time. The receipt records the source review, policy and raw-draft digests. A hand-edited assessment cannot authorize rendering.

For an interval [L, U] a target can be strictly outside, strictly inside, at either endpoint, or equal to both. Compute with unrounded values. Evidence for a gain of **at least** T needs L ≥ T under this profile. A claim **strictly above** T needs L > T. The point meeting T is reported separately. A closed interval containing zero leaves direction inconclusive. A nonsignificant contrast supplies no equivalence margin or equivalence design. A commercial threshold remains an investigation rule subject to decision authority. The current profile supports a fixed-horizon independent difference of two binary proportions with the specified unpooled two-sided 95% normal interval. Sparse, dependent and sequential designs need their own analysis.

Materiality policies assign main, exhibit, notes, appendix and register. Every modeled loss and zero-lift row must remain in primary view. A strictly positive nonzero row may appear in an appendix or be excluded with its approved reason. Policy requires the operational gate, authority, material risk and alternative in the main narrative or visible exhibit. The district policy additionally places net contribution per eligible request at the observed lift and worst downside in the primary artifact, preserves the adverse direction of misrouting, and names the missing spillover estimate. The depot preference survey remains in the register with an explicit source reason. Full source records remain accessible independently of page composition.

## Depot release and visual review

Open the [editable PowerPoint](depot/release/presentation.pptx), [two-page print report](depot/release/report.pdf) or [offline interactive dashboard](depot/release/dashboard.html). The [calculation ledger](depot/release/calculations.json) and [candidate receipt](depot/release/candidate-receipt.json) connect them to the first constrained reply. The [slide export](depot/release/presentation.pdf) provides separate geometry and typography evidence. A rebuild from this zero-correction reply produced byte-identical HTML, report and ledger and pixel-identical slide and report contact sheets to the earlier corrected typed release.

Staffed booking completed 240/1,000 exchanges and self-service completed 200/1,000. The difference is −4.00 pp with SE 1.8504 pp and 95% CI [−7.63, −0.37] pp. The entire interval lies below zero and the +1.50 pp investigation threshold. The three-by-three monthly sensitivity ranges from USD −13,600 to +7,800, and zero lift with zero inventory loss still costs USD 1,800. The packet leaves neighboring-depot stockouts unmeasured.

| QA dimension | Observed result |
|---|---|
| Native editability and visual geometry | Four slides, 36 editable text regions, 16 table cells, one linked embedded chart workbook and four notes. Maximum audited mark error 1.97 pixels against the 4.5-pixel tolerance at 1,200 × 675. The short threshold label cleared the measured text budget. An earlier title overstated losses at +4 pp. The final title states the actual USD +800 cell. [Slides](depot/proofs/presentation.png) · [Package checks](depot/package-qa.json) |
| Print | Two portrait A4 pages with selectable text and vector uncertainty marks. Page one gives the decision, uncertainty, counts and method. Page two gives every scenario and source index. A two-column source register cleared a first-pass pagination issue. Every final cell and material clause agrees with the verified ledger. [Report pages](depot/proofs/report.png) |
| Dashboard | Full desktop and narrow-screen captures inspected. Enlarged chart labels on mobile. Zero lift and zero loss are selected on load. No document overflow at 320, 390 or 1,280 CSS pixels. Changing each selector updates the accessible output and highlights the correct cell for all nine combinations. The native disclosure responds to Enter and exposes four source records. [Desktop](depot/proofs/dashboard-1280.png) · [Mobile](depot/proofs/dashboard-390.png) · [Browser results](depot/browser-qa.json) |
| Reader and host evidence | Engineering checks establish numerical agreement and limited interface behavior. Independent readers have not tested decisions or risk recall. Codex completed seven new turns. Ordinary Claude authentication remains unavailable. PowerPoint desktop edit/save/reopen on both engines remains open. |

## Reproduce

Run at the repository root. Candidate assessment requires the core Python dependencies. For rendering and browser QA install [the study requirements](requirements.txt), supply local Arial regular/bold and Georgia TTF files, LibreOffice and an installed Chromium browser. Use a fresh release directory. The build performs the candidate gate before writing any artifact.

```sh
epi_python=build/native-venv/bin/python
epi_study=studies/ingestion
epi_case="$epi_study/depot"
epi_out=build/depot-replay
epi_fonts='/System/Library/Fonts/Supplemental'
"$epi_python" "$epi_study/evaluate.py" --reports build/claim-audits > build/ingestion-results.json
"$epi_python" "$epi_study/probe_diagnostics.py" > build/ingestion-diagnostics.json
cmp build/ingestion-results.json "$epi_study/results.json"
cmp build/ingestion-diagnostics.json "$epi_study/diagnostics.json"
"$epi_python" scripts/candidate_claims.py "$epi_case/constrained/answer.txt" "$epi_case/source.md" "$epi_case/reviewed-inputs.json" "$epi_study/policies/depot.json"
"$epi_python" "$epi_study/cross_format.py" "$epi_case/constrained/answer.txt" "$epi_out" --font-dir "$epi_fonts"
soffice --headless --convert-to pdf --outdir "$epi_out" "$epi_out/presentation.pptx"
"$epi_python" "$epi_study/audit_outputs.py" "$epi_out" --screens build/depot-print
"$epi_python" "$epi_study/browser_qa.py" '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome' "$epi_out" --screenshots build/depot-web
"$epi_python" -m unittest discover -s "$epi_study" -v
```

The candidate CLI returns exit 0 for verified, 2 for review required and 3 for rejected. Pass `--inspect-only` to disable correction. To replay a model treatment in a new authenticated session, use `python3 studies/reliability/evaluation/run.py depot constrained build/new-codex-sample`. Substitute `registry` for the prompt-only control, or `structured` or `free` for the earlier treatments. The repeat of a registry treatment uses its parent prompt and settings digest. Validate a new reply as fresh evidence. Compare the [architecture and next task](../../docs/PROJECT_STATE.md) before extending the supported methods or output profiles.
