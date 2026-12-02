---
name: one-page-rfc
description: "Write a brief one-page RFC after a decision is made, to inform teammates or give a leader a fast review. Defaults to Markdown; adapts to any user-specified output format."
---

# One-Page RFC

Turn a **made decision** into a brief, scannable doc for teammate alignment or fast leader review.

## Steps

1. **Confirm the decision**: Pull context from the conversation, code, or docs. Only ask a question if the decision itself or its scope is missing.
2. **Pick format**: Output Markdown by default. If the user names another format (e.g., Lark/Feishu doc, Slack message, HTML, plain text), adapt the output to that format while keeping the same sections and brevity.
3. **Draft within 150–300 words**: Lead with the decision. Link out to specs, PRs, or benchmarks instead of pasting them in.

## Template

```markdown
# RFC: <Concise Title>

**Decision:** <1–2 sentences stating what we decided.>
**Owner:** <name> | **Date:** <YYYY-MM-DD>

## Context
<2–3 sentences: what triggered this and why now.>

## What Changes
- <Concrete change, interface, or workflow>
- **Out of scope:** <optional, only if easily misunderstood>

## Why This Way
- <Primary reason + concrete evidence>
- **Tradeoff:** <main downside accepted; mention a rejected option in one line only if reviewers will ask>

## Impact & Next Steps
- **Affects:** <systems, teammates, or users>
- **Risk / Rollback:** <top risk and how to mitigate or revert>
- **Next:** <rollout step or target date>
```

## Rules

- **State, don't debate**: Write as a settled decision for review/FYI, not an open brainstorm.
- **Omit empty sections**: Drop any bullet or subsection that adds no signal.
