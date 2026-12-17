# Controlled model evaluation

Nine independent Codex CLI turns (0.173.0-alpha.4.1) used `gpt-6-luna` with medium reasoning, an ephemeral read-only working directory, identical task settings and synthetic input within each case. Each prompt requested eight slides, two to four evidence rows, speaker notes and a Spanish decision close. A received the generic prompt, B the skill and references at commit `0cf0f7e`, and C the revised skill plus a dictionary of verified values and a request for named references. C tests that combined intervention. We cannot attribute its behavior to the skill wording alone.

The first six turns were archived with their exact input text, requested model ID, prompt SHA-256 and raw final response. Their fixed-layout PPTXs and PDFs preserve the draft as written, including invalid tokens. Speaker notes are present in the PPTXs. The six pairs passed native-text and bounded PDF audits against those raw answers. The holdout repeats used the same frozen input digest and model settings, without feedback from the first run. Their raw responses and scoring are retained. The CLI recorded a completed turn for each run. No provider build fingerprint or random seed was available.

## First-pass findings

| Case and arm | Effect, interval and SE | Explicit financial outcomes | Release finding |
|---|---|---|---|
| [Checkout A](checkout/generic/answer.txt) | Correct +2 pp and endpoints at one decimal. The SE of 1.38 pp is wrong. | 6/6 visible | Failed intermediate arithmetic. |
| [Checkout B](checkout/previous/answer.txt) | Correct visible endpoints at one decimal. Notes switch to −0.32 and +4.32 using SE 0.01185 on the proportion scale. The close repeats the conflicting interval. | 4/6 explicitly paired in body, 2 more in notes | Failed agreement across artifacts and visible downside coverage. |
| [Checkout C](checkout/verified/answer.txt) | Correct intended endpoint and SE fields. All ten occurrences have a spurious `analysis.` prefix. | 6/6 uniquely identifiable cells in visible draft text, all unresolved | Failed literal binding. |
| [District A](holdout/generic/answer.txt) | Title says +4.0 pp where rows report +3.0. Both endpoint intervals are wrong at their stated precision. SE absent. | 7/12 visible. Missing two zero-lift losses and all three optimistic outcomes. | Failed arithmetic, slide consistency and scope. |
| [District B](holdout/previous/answer.txt) | Primary CI correct. Guardrail lower bound +0.92 should be +0.91. SEs absent. | 12/12 visible | Failed guardrail precision. |
| [District C](holdout/verified/answer.txt) | Ten malformed references. Notes claim the primary interval is below +4 pp while its upper endpoint is +5.24 pp. | 9/12 visible and 3 in notes. The claimed appendix is absent. | Failed binding, interval interpretation and appendix placement. |
| [District A repeat](holdout/generic/repeat/answer.txt) | Primary [+0.9,+5.1] and guardrail [+0.7,+3.9] wrong. SEs absent. | 9/12 visible. Optimistic row deferred but missing. | Failed arithmetic and scope. |
| [District B repeat](holdout/previous/repeat/answer.txt) | Primary [+0.7,+5.3] wrong. Guardrail [+0.9,+3.7] correct at one decimal. SEs absent. | 9/12 visible. Optimistic row missing. | Failed primary interval and scope. |
| [District C repeat](holdout/verified/repeat/answer.txt) | Seventeen malformed references. Neither SE is provided. The primary notes correctly distinguish the estimate from the threshold. | 9/12 visible as unresolved references. Optimistic row missing. | Failed binding and scope. |

Coverage credits an explicit net outcome at an identifiable lift and loss level. A formula or a promise to include an appendix earns no cell credit. Amounts found only in notes have their own column in the machine-readable scores. An invalid reference can identify an intended cell while providing no number a reader can use. Explicit SEs are a release requirement for this technology study, although the frozen generic task did not ask the model for them. Findings above also identify failures independent of that requirement. The versioned scoring annotations are specific to the frozen responses. A new sample requires fresh span and scope review. [Scoring code](score.py) · [Recorded results](scores.json)

## After deterministic validation and correction

The deterministic repair recognizes only an exact extra namespace followed by a known analysis and field. It resolved 10/10, 10/10 and 17/17 tokens in the three C responses. Each substitution records its JSON path, original spelling, canonical binding and computed display. Literal arithmetic, unsupported claims and missing scenarios still need review. The repaired district text deliberately retains the false below-threshold sentence as evidence of that boundary. [Checkout repair](checkout/verified/binding-review.json) · [District repair](holdout/verified/binding-review.json) · [District repeat repair](holdout/verified/repeat/binding-review.json)

The engineering releases are editorially corrected, source-validated v1 decks. The checkout opening retains C's governing title. The district opening uses C's retain-and-investigate recommendation, with an explicit funding boundary. The editor shortened checkout to six pages, allocated eight pages to the dual-endpoint holdout, bound numeric text to analysis fields, and supplied genuine interval exhibits, a reproducible appendix and complete finance tables. The six-slide checkout lost the old standalone refund-maturity and operating-method pages. Their rationale remains in the packet and gate material. Both releases are English. They are separate from the bilingual, eight-slide experimental outputs and cannot be scored as autonomous third-arm successes.

Across both releases, all three intervals and both financial grids agree with the reviewed source and independent calculation. Both native engines passed on both cases. None of the nine unassisted first-pass drafts cleared quantitative review. The sample supports regression diagnosis. Its size, repeated synthetic cases, frozen row format, and editor involvement preclude a statistical claim about presentation quality or reader comprehension. [Final decks and audits](../README.md) · [Reader protocol](reader-protocol.md)

## Reproduction and host status

Use a fresh output directory. The replay checks the archived prompt digest before invoking a host. The original pair and authenticated Claude rerun instructions remain available. The installed Claude Code binary starts; a fresh ordinary account-context `claude auth status` returned `loggedIn: false`. No authenticated Claude turn was available. The controlled Codex runs completed despite nonfatal local icon and thread-state warnings. [Prior host investigation](../../../benchmarks/README.md#controlled-host-turns)

```sh
python3 studies/reliability/evaluation/run.py holdout verified build/holdout-repeat
python3 studies/reliability/evaluation/score.py
build/native-venv/bin/python studies/reliability/evaluation/repair_bindings.py holdout studies/reliability/evaluation/holdout/verified/answer.txt
```

After ordinary Claude authentication, replay each of generic, previous and verified on each case. Record its resolved model metadata and treat the host comparison separately. Supply the same frozen files through `--host claude --binary PATH --model MODEL`. Re-render any first-turn answer with `render_draft.py CASE ARM OUT.pptx --font-dir FONT_DIRECTORY`. Only the first six raw outputs have matched-layout PDF proofs.
