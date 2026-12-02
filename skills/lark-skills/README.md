# lark-skills

A single lightweight loader skill for Feishu / Lark (`lark-cli`).

`lark-cli` bundles 25+ skills covering Docs, Wiki, Base, Sheets, Slides, IM, Calendar, Meeting, Drive, Task, Approval, Apps, and more. Installing all of them adds permanent context overhead on every turn. `lark-skills` replaces the full bundle with one router/loader skill that dynamically discovers and reads embedded skills on demand via `lark-cli skills list` and `lark-cli skills read`, staying automatically in sync with your installed `lark-cli` version.

## Prerequisites

- [`lark-cli`](https://github.com/larksuite/cli) installed and available in `PATH` with `lark-cli skills` support (`lark-cli skills list`).

## Installation

Using [`skills`](https://github.com/vercel-labs/skills):

```sh
# Install into the current project
npx skills add FinleyGe/skills --skill lark-skills

# Install globally (user-level)
npx skills add FinleyGe/skills --skill lark-skills -g
```
