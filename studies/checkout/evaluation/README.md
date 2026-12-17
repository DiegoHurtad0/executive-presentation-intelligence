# Controlled presentation-generation trial

**One paired observation, 6 December 2026.** Both Codex processes used CLI 0.173.0-alpha.4.1, model `gpt-6-luna`, medium reasoning, an ephemeral session, a fresh empty directory and read-only sandbox. The common prompt, synthetic source, target audience, eight-slide count, JSON output, English/Spanish condition and downstream Python layout were identical. The treatment added the canonical skill and its decision, storyline and contract guidance inline. Both processes returned valid JSON and exited successfully. The local private event streams showed no command executions. This tests the effect of providing the instructions in context. Earlier discovery and explicit skill-invocation studies exercise other host behaviors.

[Common prompt](prompt.txt) · [Generic answer](generic.json) · [Skill-guided answer](skill.json) · [Generic rendered draft](proofs/generic.pdf) · [Skill-guided rendered draft](proofs/skill.pdf) · [Machine scores](scores.json)

**Both drafts contain numerical errors.** They are preserved verbatim as evaluation specimens. Use the [verified reference presentation](../proofs/reference-python.pdf) for the reconciled analysis.

| Criterion | Generic prompt | Skill-guided prompt | Method |
|---|---|---|---|
| Source and numerical fidelity | Correct 100/1,000 and 120/1,000. Reports SE 1.26 pp and interval −0.47 to +4.47 pp | Same counts. Reports −0.7 to +4.7 pp, correct to one decimal. Notes give SE 1.38 pp, incorrect at two decimals | Independently recomputed SE 1.39857 pp. Annotated spans in slide 3 checked at their own precision |
| Financial reconciliation and omissions | All six net scenarios visible on slide 6 | Scenario inputs visible. Four net outcomes in notes. Omits the two zero-lift net losses | Compared to the six-cell sensitivity oracle |
| Citations | 8/8 slides reference existing records. Slide 7 notes also describe backlog items in R10 without citing it | 8/8 resolvable. Slide 1 notes mention the cached confirmation detail in R8 without citing R8 | Automated ID resolution and separate editorial review of whether cited records support the text |
| Competing evidence and causal interpretation | Rejects substitution of dashboard sessions and service contacts for randomized-user evidence | Same. Keeps production rollback and scope restrictions explicit | Reviewed against R2, R4, R5 and R8 |
| Uncertainty and authority | Correctly keeps equivalence open and defers release despite erroneous interval | Makes the same distinction. Spanish closing makes a new proposal sound less conditional than R9 | Source review of titles, body and notes |
| Narrative and action titles | Clear decision, methods, discrepancy and gate. The close repeats the decision in an English title | Shorter decision opening. Spanish closing title and body. Some middle titles describe the method rather than its implication | Editorial assessment after seeing both answers, unblinded |
| Language | Spanish body on final slide, English title and context. Repeats the wrong interval in Spanish | Final title, context and row content in Spanish. Both use the common English source-footer label | Direct observation of rendered pages |
| Chart selection and hierarchy | Proposes interval and sensitivity exhibits. Actual output uses 32 labeled text rows | Proposes both exhibits. Actual output uses 31 labeled text rows | Fixed comparison renderer controls geometry. The proposals were captured as text, not implemented by the models |
| Information density | 597 visible words excluding footers, three row details exceed 90 characters | 535 visible words excluding footers, zero over the detail limit | Whitespace-token count of titles, context, headings and details |
| Native editability and reproducibility | 96 editable text regions, eight notes, no chart workbook | 94 editable text regions, eight notes, no chart workbook | Actual authored PPTX and bounded PDF checks. Saved JSON can be rendered again independent of model variability |

The generic draft communicates the financial downside more completely. The skill draft preserves the displayed interval more accurately. Neither would pass a quantitative release review. The fixed text layout makes the two treatments comparable but limits conclusions about visual design or a model's ability to author charts. No human reader participated, and a single example per arm cannot establish a performance advantage.

## Rerun and reader materials

From the repository root, use a fresh output directory for each command. The harness sends the synthetic packet to the authenticated model. Keep the verbose event logs local.

```sh
python3 studies/checkout/evaluation/run.py generic build/pair-generic-repeat --model gpt-6-luna
python3 studies/checkout/evaluation/run.py skill build/pair-skill-repeat --model gpt-6-luna
python3 studies/checkout/evaluation/score.py
```

The score command evaluates the saved, annotated responses. A fresh stochastic response needs new span annotations and source review. For a human trial, assign one anonymized PDF per reader, conceal the prompt condition and balance product, finance and technical roles. Use identical exposure time. Ask for the decision, assigned counts, interval interpretation, two +1 pp financial scenarios, and the next gate. Score one point per correct item. Treat confirmed commercial success, equivalence, immediate approval or a known refund rate as critical errors. The answer key is in the [ghost deck and source register](../ghost-deck.md). Retain per-item results and completion times. Score before revealing the conditions.

**Claude Code.** After the user renews authentication through the ordinary Claude Code login flow, run the [existing controlled invocation](../../../benchmarks/README.md#controlled-host-turns) to verify the session, then run the two commands below with the same installed binary and supported model ID. The local CLI help confirmed the model, effort, empty tool list, project settings and JSON output flags. The authenticated Claude pair remains unverified.

```sh
epi_claude=build/claude-smoke/node_modules/@anthropic-ai/claude-code-darwin-arm64/claude
python3 studies/checkout/evaluation/run.py generic build/claude-generic --host claude --binary "$epi_claude" --model sonnet
python3 studies/checkout/evaluation/run.py skill build/claude-skill --host claude --binary "$epi_claude" --model sonnet
```

Record the resolved model ID from both host logs before comparing. Desktop PowerPoint has its own [edit/save/reopen gate](../../../docs/NATIVE_RENDER_STUDY.md#compatibility-regression-follow-up-4-december-2026).
