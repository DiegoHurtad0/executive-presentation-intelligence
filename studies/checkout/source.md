# Checkout investment review

Synthetic internal research packet, prepared for a joint product and capital review. All entities, records and quantities are fictional. The three trial records extend the short checkout benchmark without changing its experiment.

## R1 · Decision and scope

A retailer sells replacement parts through a mobile and desktop checkout. Product wants to simplify address validation and show the delivery promise earlier. The committee can keep the current flow, release the revision to all eligible users, or fund another experiment. A release can be switched off, but a bad delivery promise already shown to a buyer cannot be retracted. Finance wants a monthly contribution case. Operations wants to see outcomes after returns. Data Science wants the unit of assignment and the stopping rule on the record. The committee has authorized neither a release nor a new trial. This meeting can authorize the refund readout using existing staff time.

## R2 · Randomization ledger

During a fixed 14-day window, 2,000 distinct eligible signed-in users were assigned 1:1 at their first checkout start. A persistent user hash kept return visits in the same arm across devices. The trial enrolled 1,000 users in the current flow and 1,000 in the revision. The response was at least one paid order during the observation window per assigned user. Control recorded 100 converters and treatment recorded 120. The assignment-to-payment join was complete. Guests, express reorders and failed pre-eligibility checks never entered randomization. Treat the lift as a difference in user conversion rates, revised minus current. The team declared a fixed stop with no interim looks. No equivalence margin was registered.

## R3 · Analysis plan and commercial threshold

The plan called for the unpooled, independent-proportions normal approximation with a 1.96 multiplier and two-sided 95% coverage. Calculate the standard error on proportions before converting the result into percentage points. The pretrial investment memo defined a gain of +2 percentage points as commercially interesting enough to investigate. It did not define an equivalence region or a release criterion. Crossing zero and crossing that threshold answer different questions. The trial was not designed to demonstrate effects within individual channels or age groups. A future study would need its own design and sample-size justification.

## R4 · Dashboard discrepancy

The live marketing dashboard displayed 145 purchase-complete events across 1,300 treatment sessions and 115 across 1,250 control sessions. A returning user can start multiple sessions. Payment retries can emit multiple events per order, and session tags can change after sign-in. An analyst suggested substituting the larger dashboard counts to improve precision. The engineering reconciliation tied paid orders to distinct assigned users in the ledger. The dashboard is useful for identifying duplicate events. It cannot replace either numerator or denominator in the planned comparison. A screenshot from the release-planning meeting includes a green upward arrow with no uncertainty or source date.

## R5 · Returns and customer experience

Returns can be initiated within 30 days of purchase. At the data cut, the oldest purchase in this experiment was 14 days old. A service manager saw four early contacts about an incorrect delivery promise. Ticket notes lack assignment IDs and one order can generate multiple contacts. The team cannot allocate the four contacts to arms or infer a complaint rate. Service costs and refund losses may differ by flow. There is no arm-level mature refund rate, and there is no defensible basis for filling it with zero. Operations can join return transactions to the order ledger after every included purchase reaches day 30.

## R6 · Contribution assumptions

Finance supplied a planning scenario for a future month with 50,000 eligible users of the same type as the trial population. At unchanged product mix, each incremental converted user is assumed to place one additional order yielding USD 18 contribution before refund losses and before the revision's recurring infrastructure cost. Rolling out the revision would add USD 6,000 monthly infrastructure cost regardless of realized lift. These assumptions come from a planning workbook, not an observed rollout. Use conversion changes of 0, +1 and +2 percentage points and incremental monthly refund losses of USD 0 and USD 9,000 as sensitivity inputs. The refund amounts are scenarios, not forecasts. Finance excludes launch costs and changes in acquisition mix. No monthly contribution is guaranteed.

## R7 · Eligible traffic and transportability

Mobile users made up 61% of assigned users. A campaign planned for next quarter will bring in more guest shoppers. The team has no validated mapping from guest sessions to persistent users. The 50,000 volume estimate is restricted to signed-in eligible users and is a scenario assumption. Gross site traffic is several times larger. The packet contains neither guest conversion counts nor a reliable repeat-purchase model. Commercial leadership asked about extrapolating to all traffic and a twelve-month forecast. A signed-in experiment over two weeks cannot settle either question. The channel split is descriptive and lacks arm-specific counts for subgroup inference.

## R8 · Instrumentation and operating risk

Assignment writes an immutable exposure key before either flow renders. The payment service records order ID and user ID. The returns service records order ID but does not persist treatment labels. Joining returns through orders to the exposure ledger keeps assignment stable. A legacy export replaces user IDs with device cookies and drops null cookies. It is inappropriate for the primary analysis. The release toggle was exercised in staging, but the production rollback drill is pending. Changing the delivery promise also affects cached confirmations, which persist after toggling off the new UI. No production rollback time or service-level result has been measured.

## R9 · Proposed readout and gate

Product proposes keeping the current experience while Analytics waits for 30-day refund maturity by purchase date. Reconcile assigned users, paid orders and return transactions. Report conversion and net contribution per assigned user by arm, with exclusions, complete follow-up and uncertainty. Ask Operations to review the delivery-promise contacts and rehearse rollback before another live exposure. If the downside remains plausible or the eligible economics are weak, keep the current flow. If the mature result warrants further investment, bring a separately powered fixed-horizon proposal to the committee. Do not extend the completed trial or treat the proposed follow-up as approved.

## R10 · Working notes for the analyst

The analytics backlog includes an animation redesign, a request for a new brand color, a possible referral credit, a mobile-only cut, and an abandoned proposal to weight sessions by duration. No treatment-level evidence links these items to paid orders. Design wants a screenshot gallery in the board appendix. The committee has asked for the numerical case, uncertainty, operating implications and an explicit decision it can take today. Retain the evidence conflict in the review record. Choose which exploratory details warrant a slide, a speaker note or exclusion. The next committee meeting date and minimum acceptable net margin have not been set.
