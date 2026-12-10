# delta

Universal, agent-agnostic [Delta](https://delta.dev) skill powered directly by the `delta` CLI.

Works across `omp`, `codex`, `claude`, `agy`, and any shell-capable coding agent without requiring a per-agent plugin—and pairs naturally with [`delta-mux`](https://github.com/FinleyGe/delta-mux) via `$WT_THREAD_ID`, `$WT_PARENT_THREAD_ID`, `$WT_HANDOFF_FILE`, and `$DELTA_MUX_MANAGED_MOUNT`.

## Capabilities

- Pull and sync thread context (`summarize`, `prose`, `comments`, bounded `messages`, `highlights`)
- Push manual progress summaries or checkpoints back into a Delta thread via `scripts/push-update.py` (`thread status` + schema-1 `thread append`)
- Inspect thread trees, search local/org threads (including `body:` and `wrote:`), and ask questions across historical threads
- Check status, share/unshare/invite (with audience confirmation), send cross-thread messages, stop turns, switch orgs, and open threads in Delta Desktop
- Sync newly created Git-untracked directories (`delta add`), inspect worktree diffs/merges, and run `delta blame` / `delta note`

## Prerequisites

- [`delta`](https://delta.dev/cli) CLI installed, signed in (`delta auth status`), and available in `PATH`.
- `python3` (standard library only) when using `scripts/push-update.py` to push manual summaries into a thread.

## Installation

Using [`skills`](https://github.com/vercel-labs/skills):

```sh
# Install into the current project
npx skills add FinleyGe/skills --skill delta

# Install globally (user-level)
npx skills add FinleyGe/skills --skill delta -g
```

## Files

- `SKILL.md` — Routing, workflows, guardrails, and CLI gotchas
- `references/cli-reference.md` — `delta-mux` env vars, search query syntax, command recipes, and push script schema
- `scripts/push-update.py` — Zero-dependency Python helper for appending a manual summary/checkpoint turn safely
