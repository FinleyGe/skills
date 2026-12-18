---
name: greenfield-architecture
description: Design a clean-slate (greenfield) system architecture from first principles, ignoring legacy constraints first and optionally mapping a migration path for existing codebases.
disable-model-invocation: true
---

# Greenfield Architecture

Design the cleanest architecture a system would have if built from zero today—free from legacy inertia—then (when working in an existing repo) compare it against reality.

## Mode & Safety

- **Read-only by default**: Deliver an architecture design in chat (or a user-specified doc path). Edit source files or generate project scaffolding only after the user explicitly asks to implement it.
- **Language**: Write the output in the user's language.

## Steps

1. **Lock constraints & invariants**: Extract the core jobs to be done, non-negotiable invariants (correctness, security, consistency), scale/latency envelope, operational budget, and external interfaces from the conversation.
   - Ask targeted questions only when a missing answer would flip a major architectural choice; otherwise record remaining gaps as explicit **Assumptions**.
   - *Done when*: Every load-bearing constraint is either confirmed or listed as a falsifiable assumption.

2. **Design the clean-slate architecture**: Derive the simplest coherent system that satisfies Step 1.
   - In an existing repository, complete this clean-slate target *before* inspecting legacy implementation details so current abstractions do not anchor the design.
   - Partition into modules or services by **state ownership and change cadence**, rather than technical layers alone. Prefer a modular monolith unless independent scaling, isolation, or deployment cadence requires distribution.
   - For each **load-bearing decision** (storage, sync vs. async, boundaries, stack), state the chosen option, the strongest rejected alternative, the accepted tradeoff, and whether it is a one-way or two-way door.
   - *Done when*: Every component owns a clear boundary and state, end-to-end data/control flow is traced, and every major choice names its tradeoff.

3. **Stress-test & define the walking skeleton**: Challenge the design against its top 3 failure modes (data loss, partial failure, load spike, misuse) and trim anything unnecessary for v1.
   - Define the **walking skeleton**: the smallest end-to-end vertical slice that proves the architecture under real constraints.
   - *Done when*: Top failure modes have concrete mitigations, v1 non-goals are named, and the walking skeleton is specific enough to build first.

4. **Map against the existing codebase (existing repos only)**: Skip this step for brand-new projects.
   - Now inspect the current codebase and compare it against the clean-slate target.
   - Classify existing areas into **Keep** (aligns with target), **Wrap behind a seam** (isolate behind the target interface), or **Replace** (structural mismatch).
   - Recommend an incremental strangler-fig path or a clean-slate rebuild, citing the concrete coupling or cost that decides it.
   - *Done when*: Every major gap has a disposition and an ordered first migration step.

## Output Structure

Keep the deliverable tight, concrete, and scannable; omit any section that adds no signal:

1. **Problem, Invariants & Assumptions** — goals, hard constraints, explicit assumptions.
2. **Clean-Slate Architecture** — Mermaid diagram (components + data/control flow) and component responsibilities with state ownership.
3. **Load-Bearing Decisions (Mini-ADRs)** — decision, choice, rejected alternative, accepted tradeoff, reversibility (1-way / 2-way door).
4. **Failure Modes & Operational Profile** — top failure scenarios, mitigations, observability and deployment shape.
5. **Walking Skeleton & v1 Non-Goals** — smallest verifiable vertical slice and intentionally deferred scope.
6. **Reality Gap & Evolution Path** *(existing repos only)* — Keep / Wrap / Replace table and recommended migration order.
