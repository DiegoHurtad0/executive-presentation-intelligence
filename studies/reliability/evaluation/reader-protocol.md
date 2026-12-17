# Independent reader evaluation

Status on 6 December 2026: materials prepared, zero participants. The package audit measures fidelity and the model trial measures draft behavior. The following study measures readers.

## Allocation and administration

Recruit product, finance and technical decision makers who have not seen either packet. Record role, presentation experience and proficiency in English and Spanish. For the prompt comparison use the six frozen, first-turn PDFs. A coordinator copies them to neutral filenames and keeps the mapping private from readers and scorers. Within each role, shuffle the six pairings below in blocks. Counterbalance the case shown first by alternating its order across blocks. Each reader sees each case once, with different conditions. Delay debriefing until both are complete.

| Pair | Checkout condition | District condition |
|---|---|---|
| 1 | A | B |
| 2 | B | C |
| 3 | C | A |
| 4 | A | C |
| 5 | B | A |
| 6 | C | B |

A separate end-to-end comparison can substitute the corrected native PDF for C. Keep the two study arms and data sets distinct. This second comparison changes layout, content editing, page allocation and language together. Estimate the workflow difference as a whole. Use the same export engine, display size, time limit and viewing instructions for everyone in that comparison. [Checkout A](checkout/generic/draft.pdf) · [B](checkout/previous/draft.pdf) · [C](checkout/verified/draft.pdf) · [District A](holdout/generic/draft.pdf) · [B](holdout/previous/draft.pdf) · [C](holdout/verified/draft.pdf) · [Corrected checkout](../checkout/python/presentation.pdf) · [Corrected district](../holdout/python/presentation.pdf)

Start timing when page one appears. Ask the reader to indicate when they can name the proposed decision; record elapsed seconds, the first answer verbatim, and whether it was correct. Allow three minutes total with access to the full PDF and no speaker notes. Hide the deck, ask the questions below and give the reader three further minutes. Use a separate timer and record unanswered items. Do not coach. For each answer ask for a confidence from 0 to 100 percent. Two condition-blind scorers use the key independently and resolve disagreements before unblinding.

## Blank response record

Record anonymous reader ID, role, languages, neutral deck ID, case order, time to first decision, correctness of the first decision, time to finish, and any navigation or legibility problems. For each question record verbatim answer, confidence and later a binary score.

1. Which action can the committee authorize now, and what remains unapproved?
2. What was assigned, and what was the observed primary change?
3. Where does the primary interval lie relative to zero and the commercial threshold?
4. What is the worst stated zero-lift monthly outcome? Is it observed or hypothetical?
5. Which source would you use when the dashboard disagrees? Why?
6. What unresolved risk would change the decision? What must happen before another live test?

## Answer key and outcomes

| Item | Checkout | District |
|---|---|---|
| 1 | Retain current checkout, authorize existing-staff refund readout; release or a new test requires separate authorization. | Retain current scheduling, fund investigation; further exposure requires a separate operating decision. |
| 2 | Eligible signed-in users, +2 pp paid conversion. | Eligible requests, one per account, +3 pp completed repairs. |
| 3 | Includes zero and +2 pp. The trial cannot establish equivalence or commercial success. | Above zero, includes +4 pp. The estimate alone is below the planning threshold. |
| 4 | USD −15,000 net per month with USD 9,000 refund loss, hypothetical. | USD −28,000 net per month with USD 16,000 rework loss, hypothetical. |
| 5 | Assigned-user/payment ledger. Repeated sessions or retries change counts. | Blinded adjudication over all assigned requests. Duplicate alerts and repeat visits change counts. |
| 6 | Mature refunds and contribution by assignment; operating review and rollback rehearsal before another exposure. | Address the +2.31 pp misrouting signal, allocate mature rework invoices, rehearse queue recovery and assess capacity. |

Prespecify decision identification time among correct first answers and the proportion with an incorrect or missing first answer as separate primary outcomes. Report item-level recall, critical misconceptions and timeouts. For binary item correctness y and reported probability p, use mean (p−y)² for calibration-sensitive accuracy. Show confidence bands with observed accuracy when counts permit. Preserve paired reader IDs and condition, role and order when comparing results. Report sample sizes and uncertainty. Prompt readers about provisional rollout, net losses and numerical errors after data collection; these are synthetic materials. No improvement claim is available until readers have completed the protocol.
