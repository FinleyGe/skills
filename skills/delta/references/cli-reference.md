# Delta CLI & `delta-mux` Reference

Detailed reference consulted on demand from [`SKILL.md`](../SKILL.md).

## `delta-mux` Environment Contract

When running inside a `delta-mux` managed tab, the shell exports these variables:

| Variable | Meaning |
| --- | --- |
| `WT_THREAD_ID` | Delta thread ID bound to this workspace |
| `WT_PARENT_THREAD_ID` | Parent Delta thread ID (set for forked subthreads) |
| `WT_HANDOFF_FILE` | Path to generated handoff summary markdown on fork |
| `WT_WORKTREE_REF` | Primary worktree reference (`<uuid>#t=<timeline>`) |
| `WT_DIR` | Primary mounted worktree directory |
| `WT_DIRS` | Colon-separated list of all mounted worktree directories |
| `WT_EXTRA_DIRS` | Colon-separated list of secondary mounted directories |
| `WT_REPOS` | Mounted repository names |
| `WT_REPO` | Primary repository name |
| `WT_NAME` | Workspace / thread display name |
| `DELTA_MUX_NODE_ID` | `delta-mux` node identifier |
| `DELTA_MUX_MANAGED_MOUNT` | `1` when `delta-mux` owns the `delta thread mount` process |

When `DELTA_MUX_MANAGED_MOUNT=1`, let `delta-mux` manage mount lifecycle and tab orchestration (`delta-mux ls`, `diff`, `merge`, `fork`, `unmount`, `archive`, `open`).

## `delta thread search` Query Syntax

```sh
delta --json thread search [--local] [--subagents] [-n COUNT] [--similar-to THREAD] -- <query>
```

| Syntax | Meaning | Scope |
| --- | --- | --- |
| `"lock order"` | Exact word sequence (case/accent-insensitive, no stemming) | Local + Org |
| `a AND b`, `a OR b`, `( ... )` | Boolean grouping (`AND` binds tighter than space / `OR`) | Local + Org |
| `NOT word`, `-title:x`, `-is:archived` | Exclusion (`-` works before qualifier, phrase, or group) | Local + Org |
| `title:WORD` | Match thread name and generated title only | Local + Org |
| `body:WORD` | Match conversation body | `--local` only |
| `repo:NAME` | Threads in this repository | Local + Org |
| `from:me`, `from:USER` | Threads owned (or co-owned in org index) by user | Local + Org |
| `after:7d`, `before:2026-11-01` | Activity/creation date filters (`12h`, `2w`, `3mo`, `yesterday`, `last week`) | Local + Org |
| `during:"last week"`, `around:2026-10-10`, `created:7d` | Time-window filters (`when:` aliases `during:`) | Local + Org |
| `is:archived`, `-is:archived` | Include or exclude archived threads | `--local` only |
| `wrote:PATH#L40-L60` | Threads whose captured edits wrote current lines | Local only (applies to whole query) |
| `worktree:NAME` | Select Delta worktree for `wrote:` path | Local only |

Notes:
- `-n` defaults to `20` (max `100` for org search; `--local` also accepts `all`).
- Always place `--` before queries starting with `-` (e.g., `delta --json thread search --local -- -is:archived`).
- If `DELTA_CURRENT_THREAD_ID` is exported, wrap with `env -u DELTA_CURRENT_THREAD_ID` to avoid excluding that thread.

## Command Recipes

### Thread Inspection & Collaboration

```sh
# Sync remote updates for a thread
delta --json thread sync "$THREAD_ID"

# List local threads (or only current thread's subagents)
delta --json thread list
delta --json thread list --subagents

# Show thread projections
delta --json thread show --format summarize "$THREAD_ID"
delta --json thread show --format prose "$THREAD_ID"
delta --json thread show --format comments "$THREAD_ID"
delta --json thread show --format messages --messages 1-20 "$THREAD_ID"
delta --json thread show --format highlights "$THREAD_ID"

# Inspect full thread tree (follow next cursor if returned)
delta --json thread tree "$THREAD_ID"
delta --json thread tree "$THREAD_ID" --cursor 50

# Natural-language Q&A across threads
delta --json thread ask --thread "$THREAD_ID" "What approach was chosen?"
delta --json thread ask --local --from 'wrote:src/main.rs#L10-L40' "Why does this retry?"

# Share, invite, unshare (confirm audience/recipients with user first)
delta --json thread share --visibility organization "$THREAD_ID"
delta --json thread invite "$THREAD_ID" alice@example.com bob@example.com
delta --json thread unshare "$THREAD_ID"

# Send a message to another thread's agent (reads stdin when message omitted)
delta --json thread send "$TARGET_THREAD" --from "$THREAD_ID" "Please review the diff."
printf '%s\n' "Multiline message" | delta --json thread send "$TARGET_THREAD" --from "$THREAD_ID"

# Fork a subthread with isolated worktrees (omit --shared-worktrees for isolation)
delta --json thread fork --subthread --name "Subtask name" "$THREAD_ID"

# Merge a direct subthread into its parent (or parent into direct subthread)
delta --json thread merge "$CHILD_THREAD" --into "$PARENT_THREAD"

# Archive / unarchive / stop active turn
delta --json thread archive "$THREAD_ID"
delta --json thread unarchive "$THREAD_ID"
delta --json thread stop "$THREAD_ID"

# Open thread in Delta Desktop (no --json)
delta open "$THREAD_ID"
```

### Worktrees, File Sync, Blame & Notes

```sh
# List standalone local worktrees or a shared thread's worktrees
delta --json worktree list
delta --json worktree list --thread "$THREAD_ID"

# Preview merge changes and potential conflicts before merging timelines
delta --json worktree diff --merge "$SOURCE_WORKTREE_REF" "$DEST_WORKTREE_REF"

# Merge a source timeline into an explicit destination of the same worktree
delta --json worktree merge "$SOURCE_WORKTREE_REF" --into "$DEST_WORKTREE_REF"

# Attach or detach an existing worktree on a thread
delta --json worktree attach --thread "$THREAD_ID" "$WORKTREE_REF"
delta --json worktree detach --thread "$THREAD_ID" "$WORKTREE_REF"

# Sync a new Git-untracked directory into Delta without modifying Git's index
delta add path/to/new-dir
delta add --force path/to/ignored-file

# Attribute lines to Git commits and captured agent tool calls
delta --json blame path/to/file.go -L 10,40
delta --json blame --revision HEAD path/to/file.go

# Read or leave structured notes on file ranges
delta --json note kinds
delta --json note list --help
```

### Auth & Organizations

```sh
delta --json auth status
delta --json org list
delta --json org current
delta --json org switch "$ORG_ID"
```

## `scripts/push-update.py`

Manually appends a complete schema-1 ACP v2 turn into a Delta thread via `delta --json thread status` and `delta --json thread append`.

### Flags

| Flag | Default | Description |
| --- | --- | --- |
| `--thread <ID>` | `$WT_THREAD_ID` or `$DELTA_CURRENT_THREAD_ID` | Target thread ID, share ID, or Delta URL |
| `-m`, `--message <TEXT>` | Stdin when omitted | Agent summary / checkpoint text (`agent_message`) |
| `--prompt <TEXT>` | Omitted | Optional user heading/prompt recorded as `user_message` before `agent_message` |
| `--title <TITLE>` | Omitted | Optional `session_info_update` title |
| `--source <SOURCE>` | `delta-skill` | Producer source identifier passed to `--source` |
| `--external-id <ID>` | `manual-sync-<thread_id>` | Stable producer external ID so repeated pushes continue the same sequence |
| `--producer-name <NAME>` | Omitted (CLI defaults to `--source`) | Display name attributed in the Delta transcript (e.g., `omp`, `Codex`, `Claude`) |
| `--delta-bin <PATH>` | `delta` | Path to the `delta` binary |
| `--allow-active-turn` | `false` | Allow appending even if `producer.turn.status == "running"` |
| `--dry-run` | `false` | Query `thread status` and print the JSONL records without calling `thread append` |

### Record Sequence & Receipts

1. Queries `delta --json thread status <thread> --source <source> --external-id <external-id>` to read `producer.next_sequence` (starts at `1` for a new producer).
2. Refuses if `producer.turn` is currently `running` (unless `--allow-active-turn`).
3. Emits a contiguous sequence starting at `S = next_sequence` with `turnSequence = S`:
   - `S`: `state_update` (`running`)
   - optional `user_message` (if `--prompt` is set)
   - `agent_message` (the summary/checkpoint body)
   - optional `session_info_update` (if `--title` is set)
   - final `state_update` (`idle`)
4. Verifies every NDJSON receipt line returned by `delta --json thread append` has status `recorded` or `duplicate` and no error or `fenced` status.
