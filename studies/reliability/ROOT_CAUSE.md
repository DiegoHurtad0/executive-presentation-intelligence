# Why the original drafts failed

Reviewed the immutable [generic](../checkout/evaluation/generic.json) and [skill](../checkout/evaluation/skill.json) responses, the [packet](../checkout/source.md), the comparison prompt, the PDF audit and the rendered drafts. The saved scoring program reproduces the original flags.

| Failure | Evidence locating the failure | Regression requirement |
|---|---|---|
| Generic interval | The response used 120/1,000 and 100/1,000 and wrote the intended independent-proportions formula. It evaluated the SE as 1.26 pp. Applying 1.96 to that erroneous intermediate gives its reported −0.47 and +4.47 pp. | Independently recalculate SE from each arm and compare both signed endpoints before formatting. Reconcile workbook and appendix against the same operands. |
| Skill SE | The response retained the arm counts, design and threshold. Its notes say 1.38 pp. The true SE is 1.39857… pp. Both intermediate values yield endpoints rounding to −0.7 and +4.7 at one decimal, so the displayed endpoints could pass while the notes fail. | Bind the intermediate, endpoints and notes separately. Endpoint agreement cannot stand in for an SE check. |
| Skill financial coverage | R6 specified three lift levels and two loss levels. The skill draft included zero-lift *gross* contribution in notes but omitted both zero-lift *net* losses. The generic draft included all six. | Enumerate the Cartesian product; verify both downside cells on a visible slide. Track placement separately from arithmetic. |

The inputs, formula and interpretation were present. The generic error first appears in generated arithmetic; the skill error first appears in notes, and the scenario omission in content selection. Compression is a plausible contributor, but one output cannot reveal the model's internal cause. The comparison requested text rows rather than a calculation-aware v1 manifest. Its package and PDF audit checked fidelity to those rows, so faithful rendering passed. A separate post-generation review detected the defects. The missing enforcement point was the boundary between a model draft and release.

The subsequent [candidate-ingestion evaluation](../ingestion/README.md#what-failed-and-where) attributes defects across all nine frozen A/B/C drafts, scores 44 historical defect probes and 22 known visible cells, and distinguishes new prompt-design, admission-schema and model failures on the depot packet.
