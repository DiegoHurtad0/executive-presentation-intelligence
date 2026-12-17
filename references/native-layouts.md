# Native decision layout contracts

Both layouts read schema-v1 slides with an optional `composition`. A composition names a title claim and two sections, each containing a heading and a supporting claim ID. All three IDs must be distinct and together cover the slide claims. The title must match its governing statement verbatim. The agent authors and substantiates these statements.

| Contract | L01 Executive recommendation | L03 Side-by-side comparison |
|---|---|---|
| Required decision input | An approval or decision contract with alternatives, trade-offs, risks and next gate | Two comparable findings or clearly labeled perspectives on the same decision question |
| Section contents | Title, first claim and second claim reproduce the decision contract’s recommendation, ask and next gate in order. The right column shows its alternatives and trade-offs | Two headings and their supporting statements. Each column includes evidence record locators |
| Geometry | Shared 16:9 canvas, 0.60 in margins, 8:4 columns and 0.26 in gutter | Same canvas and margins, equal columns and aligned headings |
| Hierarchy | Token-based title, 20 pt primary statement, 18 pt alternative and 16 pt trade-off | Token-based title, 19 pt headings, 22 pt proof, 13 pt locators immediately below each proof |
| Evidence and attribution | Cite the premises for the recommendation and distinguish proposed from approved | Match the population, unit, time window and comparator, or state the difference in the body |

Both layouts retain slide caveats, source labels, speaker notes and synthetic disclosure. Semantic meaning is carried by text. Executive Blue and Scientific Intelligence are the tested palettes.

Both use measured line wrapping with the supplied regular and bold font files. Supply matching Arial faces for the measured design. Oversized content raises an error before the renderer creates its output directory. Inspect the PDF at slide size for missing text, awkward wraps and source clipping after font substitution.

Run `scripts/render_decision.py MANIFEST NEW_OUTPUT --font REGULAR_TTF --bold-font BOLD_TTF` using the optional dependencies in `experiments/native/requirements.txt`. Provide an English manifest for English boilerplate. The source packet is never executed or fetched. See the benchmark guide for the five examples and checks.

For independent-proportions uncertainty and two-way financial sensitivities, see the [analytical exhibit contracts and examples](../studies/checkout/README.md#exhibit-contracts). Recalculate the standard error, both endpoints and every net scenario from source inputs before approving the body or notes. Check translated figures against the same ledger.
