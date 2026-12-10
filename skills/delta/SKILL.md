---
name: delta
description: >-
  Use the Delta CLI to pull or sync Delta thread context and collaborator comments,
  inspect thread trees, search or ask across past threads, push manual progress summaries
  back to a thread, share/unshare/invite, send cross-thread messages, or run Delta
  worktree, blame, note, and file-sync operations. Use when invoked with /delta, when
  working inside a delta-mux worktree ($WT_THREAD_ID), or when a request references
  Delta threads, delta://thread/ links, or delta.dev/join/ URLs.
---

# Delta CLI Collaboration (`/delta`)

Agent-agnostic workflow for interacting with [Delta](https://delta.dev) via the `delta` CLI (and `delta-mux` environment variables when present).

## Resolve Environment & Target Thread

1. **Choose the transport**:
   - Run `delta --json ...` directly in the shell when local CLI access works (`omp`, `codex`, `claude`, and other shell-capable agents).
   - If a host terminal sandbox blocks `delta` from accessing its local data store or network (`Operation not permitted`), request unsandboxed execution or use host-provided Delta tools (`delta_thread`, `delta_*` MCP tools) when available.
2. **Resolve the target thread ID** in this order (never guess):
   1. Explicit thread ID, share ID, `delta://thread/...` link, or `https://delta.dev/join/...` URL from the user.
   2. `$WT_THREAD_ID` (injected by `delta-mux` into every managed tab; parent is `$WT_PARENT_THREAD_ID`).
   3. `$DELTA_CURRENT_THREAD_ID` (set inside Delta Desktop / Cloud Runner).
   4. Discover via `delta --json thread list` or `delta --json thread search --local -- <query>`.
3. **Respect `delta-mux` mount ownership**:
   - When `$DELTA_MUX_MANAGED_MOUNT=1`, `delta-mux` owns the checkout mount lifecycle. Leave mounts alone and use `delta-mux` (`diff`, `merge`, `fork`, `unmount`, `archive`) for worktree/tab orchestration.

## Workflows & `/delta` Routing

Interpret `/delta [subcommand]` or matching natural-language requests as follows:

### Pull & Sync Context (`sync`, `context`, `history`, `comments`)

1. Sync remote updates first when checking for new messages or review feedback:
   ```sh
   delta --json thread sync "$THREAD_ID"
   ```
2. Read the narrowest projection that answers the task (avoid `--format full` unless raw multi-MB logs are explicitly required):
   - **Overview / parent handoff**: `delta --json thread show --format summarize "$THREAD_ID"`
   - **Conversation + comments (default for context pull)**: `delta --json thread show --format prose "$THREAD_ID"`
   - **Collaborator review comments only**: `delta --json thread show --format comments "$THREAD_ID"`
   - **Exact numbered slice with tool I/O (max 20 messages)**: `delta --json thread show --format messages --messages 1-20 "$THREAD_ID"`
   - **Highlights (only when explicitly asked)**: `delta --json thread show --format highlights "$THREAD_ID"` (or `--current` when `$DELTA_CURRENT_THREAD_ID` is set)
3. When starting in a forked `delta-mux` tab and `$WT_HANDOFF_FILE` exists, read it; when asked for parent context, target `$WT_PARENT_THREAD_ID`.

### Push Manual Summary / Checkpoint (`push`)

Record a summary, progress update, or checkpoint into a Delta thread from an agent that does not run a continuous recording plugin:

1. Confirm what will be pushed before writing unless the user explicitly asked to push a specific summary or checkpoint.
2. Run `scripts/push-update.py` (resolved relative to this `SKILL.md` directory) rather than hand-crafting sequence numbers:
   ```sh
   python3 <skill-dir>/scripts/push-update.py \
     --thread "$THREAD_ID" \
     --producer-name "<agent-name>" \
     --prompt "<short checkpoint heading>" \
     --message "<summary markdown>"
   ```
   - Omit `--thread` to fall back to `$WT_THREAD_ID` or `$DELTA_CURRENT_THREAD_ID`.
   - Pipe long or multiline markdown on stdin instead of passing `--message`.
   - Pass `--dry-run` to inspect the generated schema-1 JSONL records without mutating Delta.

### Tree, Search & Cross-Thread Q&A (`tree`, `search`, `ask`)

- **Inspect thread hierarchy**: `delta --json thread tree "$THREAD_ID"` (continue with `--cursor N` when paginated).
- **Search threads**:
  ```sh
  delta --json thread search [--local] [-n 20] -- <query>
  ```
  - Use `--local` for unpublished local threads and for `body:`, `is:archived`, or `wrote:PATH#L40-L60` queries.
  - Put `--` before queries starting with `-` (such as `-is:archived`).
  - Prefix with `env -u DELTA_CURRENT_THREAD_ID` if searching globally and the current thread should appear in results.
- **Ask across threads**:
  ```sh
  delta --json thread ask --thread "$THREAD_ID" "<question>"
  delta --json thread ask --from '<query>' [--local] [-n 5] "<question>"
  ```

### Status, Sharing, Messaging & Org (`status`, `share`, `unshare`, `invite`, `send`, `stop`, `org`, `open`)

- **Status**: Run `delta --json auth status` and `delta --json thread status "$THREAD_ID" --source delta-skill --external-id status-probe` to report sign-in, title, share URL, visibility, upload state, and attached worktrees.
- **Share / Invite**: Always confirm audience (`organization`) or recipient emails with the user first unless already stated.
  - `delta --json thread share --visibility organization "$THREAD_ID"`
  - `delta --json thread invite "$THREAD_ID" alice@example.com`
  - `delta --json thread unshare "$THREAD_ID"` (makes private; retains explicitly invited people)
- **Cross-thread message**: `delta --json thread send <target-thread> --from "$THREAD_ID" "<message>"` (or pipe message on stdin). Because `send` wakes the recipient thread's agent, confirm the target and message when ambiguous.
- **Stop active turn**: `delta --json thread stop "$THREAD_ID"`.
- **Organizations**: `delta --json org list`, `delta --json org current`, `delta --json org switch <org-id>`.
- **Open in Delta app**: `delta open "$THREAD_ID"` (omit `--json`).

### Worktrees, Untracked File Sync, Blame & Notes

- **Sync untracked new directories** (without touching Git's index): `delta add <path...>`.
- **Preview & merge related worktrees**:
  - `delta --json worktree list [--thread "$THREAD_ID"]`
  - `delta --json worktree diff --merge <source-ref> <dest-ref>`
  - `delta --json thread merge <source-thread> --into <dest-thread>` (direct parent ↔ subthread only; preview diff first and verify merged files afterward).
- **Line attribution & file notes**:
  - `delta --json blame <file> [-L START,END]`
  - `delta --json note list|show|add|remove|kinds ...`

## CLI Gotchas

- `delta thread share` requires `--visibility organization`.
- `delta open` must be invoked without `--json`.
- `delta thread search` needs `--` before negative qualifiers like `-is:archived`, and hides `$DELTA_CURRENT_THREAD_ID` unless unset.
- `delta thread show --current` only supports `--format highlights` in the CLI; pass an explicit `$THREAD_ID` for other formats.
- `delta thread create --visibility private` requires `--organization <org-id>`; `--source` cannot be combined with `--title`.
- `delta thread merge` only merges between a direct subthread and its parent.

## Reference

Read [`references/cli-reference.md`](references/cli-reference.md) for `delta-mux` environment variables, full `thread search` query syntax, worktree/blame/note command templates, and `scripts/push-update.py` flags and receipt handling.
