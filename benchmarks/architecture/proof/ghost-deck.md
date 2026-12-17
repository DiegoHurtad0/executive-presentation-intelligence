# Inference architecture

Audience — Engineering steering committee

Should inference traffic move to the proposed service?

## Authorize shadow traffic before moving customer requests

Layout L01 · Governing claim recommend

Proposed action — Send shadow requests to the prototype with customer responses disabled. (e-three)

Decision gate — Require a rollback drill and cold-start load test before routing live requests. (e-three)

Alternatives — Move a live cohort now

Trade-offs — Shadowing costs extra capacity while leaving customer responses on the existing path.

Replay excludes spikes, cold starts and rollback behavior.

Alternative: Move a live cohort now. Shadowing costs extra capacity while leaving customer responses on the existing path.

## The prototype reduced replay p95 latency by 60 milliseconds

Layout L03 · Governing claim finding

Current service — The current service recorded 240 ms p95 on the cached replay. (e-one)

Prototype — The prototype recorded 180 ms p95 on the same hardware and workload. (e-one, e-two)

The replay measured cached requests at 40 requests per second. Peak costs remain unknown.

The design memo calls the pipeline production-ready. The available evidence covers replay and unit tests. The untested queue rollback is a reason to retain the current response path.
