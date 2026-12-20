# Decision log

## 001 — A realistic app with structured output
Ticket triage gives exact labels (code-checkable) and free text (judge-checkable) in one response.

## 002 — Layered checks
valid JSON → category → urgency → length → banned phrases → judge ≥ 4. A case passes only if all pass.

## 003 — Judge = stronger model + rubric + allowed facts
Haiku as the app, Sonnet as the judge; the rubric lists the facts the app may state, so "invented" is defined.

## 004 — Stub provider for offline runs
Keyword rules returning JSON, labelled "STUB RUN" on every chart and in the README. Purpose: tests and CI without a key, never published as results.

## 005 — Regressions gate
`--gate` exits 1 if any case passed on the first version and fails on the last. CI example in `docs/`.
