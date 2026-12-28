# Architecture and design

- Clients: demo partner key, region, language and segment.
- Tickets: foreign key, category, business-impact priority, current state, responsible team, timestamps, optimistic version.
- Events: foreign key, action, previous/next state, actor label, event time.

Open → In progress → Resolved → Closed. Waiting-client is a reversible handoff state. A transaction commits ticket updates and corresponding events together. Stale versions and invalid transitions are rejected. SQLite indexes support queue and deadline access.

Deployment, language, maximum budget and all required features must be satisfied. Ranking sorts compatible modules first, then feature coverage, constraint mismatch count and cost. No clinical or product suitability claims are made.

Testing checks data reconciliation, workflow conflicts, history, deadlines, matching constraints and API responses. Fixed-reference sample results are reproducible. Live service deadlines use UTC.
