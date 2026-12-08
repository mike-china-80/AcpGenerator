# Achat web CLI — human-readable mirror (English)

> Derived from old_spec/achat-web-cli.spec — the .spec file is the single authority;
> this mirror states no rule the .spec does not state.

## What this is

A command-line application where a user describes a purchase need in natural
language. A Mistral-based agent plans and drives the web research, analyses
product sheets, compares offers, and proposes (then, on human validation,
executes) the purchase on an e-commerce site. The result is shown in the
console and as a standalone static HTML report.

## Goals

- Product search from a natural-language intention.
- Technical-sheet analysis with a justified 0-5 star rating per product.
- Structured offer comparison (price, vendor, delivery, reviews, rating).
- Static self-contained HTML report (opens via `file://`, no server).
- Cart preparation and checkout with systematic human confirmation before any
  payment.
- End-to-end testable without a Mistral API key (mock provider).

## Out of scope for V1

- Fully automated payment without human validation.
- Multi-user accounts, mobile app, hosted report, strong-auth sites.

## Architecture in one picture

```mermaid
flowchart LR
  CLI --> Orchestrator --> LLM[Mistral agent - plan, rate, decide]
  Orchestrator --> Engine[deterministic engine - http, extractors, offers]
  Engine --> Action[cart, checkout - human guardrail]
  Orchestrator --> Report[static HTML report]
```

The LLM decides and rates; the code executes. No purchase action leaves an
unvalidated LLM output.

## Where the rules live

All normative clauses and acceptance criteria are in
[old_spec/achat-web-cli.spec](achat-web-cli.spec). Run monitoring and control of this
CLI are specified in [old_spec/monitoring.spec](monitoring.spec); the web/Docker
interface over the ACP is out of scope, because Part A section 2 of
[old_spec/acpgen_and_monitor.spec](acpgen_and_monitor.spec) admits no network
listener besides the L5 local desktop monitoring GUI.
