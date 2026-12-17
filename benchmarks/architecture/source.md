# Inference architecture

Synthetic research packet for engineering steering committee.

## Record 1

A replay of 10,000 cached requests at 40 requests per second measured p95 latency of 180 ms for the prototype and 240 ms for the current service on the same hardware. Traffic spikes and cold starts were excluded.

## Record 2

The architecture review found a new queue boundary with no tested rollback. An earlier design memo calls the pipeline production-ready, but the team has only executed replay and unit tests. Operating cost at peak load has not been measured.

## Record 3

Engineering proposes shadow traffic with no customer-visible responses, then a rollback drill and cold-start load test. The service owner will consider limited live traffic only after those results are reviewed.
