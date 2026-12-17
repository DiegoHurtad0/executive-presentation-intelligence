# Presentation contract v1

Use the [JSON Schema](../assets/schemas/presentation-v1.schema.json) and [campaign example](../examples/campaign/deck.json). The validator accepts one JSON manifest and reads the bundled schema. Source locators are descriptive strings and are never opened by the validator. A source ID identifies a provenance record and a slide footer can show that ID without exposing a private path.

Sources support evidence records, which support claims. A quantitative claim cites the evidence for each of its listed metrics. Exhibits carry claim IDs and slides list both their claims and exhibits. A plotted metric must be in an exhibit claim and use the declared axis unit. One schema governs the manifest, while the Python checks handle cross-record semantics and arithmetic.

Use decimal strings up to 18 integer and 12 fractional digits for independent reproduction. The ordered operations are sum of one or more operands, difference of two, ratio of sums (separate numerator and denominator arrays), and rate differences in percentage points or basis points from two proportions in current/baseline order. Values use exact rational arithmetic with half-up rounding to the precision stated in the metric. Claimed results must equal the rounded output and use at most the declared decimal places. Record the estimand, population, period, data maturity and missingness in the evidence and metric definitions.

An evidence kind identifies the origin or study design. Epistemic status, verification, causality, implementation and approval are separate claim fields. The preview screens causal declarations against documented evidence kinds and methodology. A human reviewer must still assess whether the evidence identifies the asserted causal effect and whether wording, charts and uncertainty tell the same story.

Run from the skill directory.

```sh
python scripts/validate_deck.py examples/campaign/deck.json
```

The validator checks declared facts and links. Review source truth, free-text claims, arithmetic operands against the source register, authorization, actual chart rendering, and executive relevance independently.

For a part expressed as a percentage, use `percentage-of-total` with the raw source numerator and denominator arrays and unit `%`. For example, 120 conversions among 1,000 assigned users yields 12.00%. Keep the original denominator available for audit. For comparative decisions, [native layout contracts](native-layouts.md) describe optional compositions.

## Quantitative v1 extension

The optional `analyses` collection records named study calculations, reviewed source operands, period, population, limitations, thresholds and units. Claims link them with `analysis_ids`. Slides bind the governing title and notes to named quantities, use `claim_rows` for displayed supporting claims and declare main or appendix placement through `section`. An interval exhibit specifies an analysis ID and axis bounds in pp. A sensitivity exhibit specifies an analysis ID and row placement. Analytical decks require an explicit packet and independent review file for the native release path. [Manifest, review files and runnable commands](../studies/reliability/README.md)
