# skills

Personal collection of reusable [Agent Skills](https://skills.sh/) for backup and sharing, installable via [`npx skills add`](https://github.com/vercel-labs/skills).

## Available Skills

| Skill | Description | Install |
| --- | --- | --- |
| [`delta`](./skills/delta/) | Universal Delta CLI skill for pulling/syncing thread context & comments, pushing manual summaries, searching/asking past threads, sharing, and worktree/blame/note operations across any agent. | `npx skills add FinleyGe/skills --skill delta` |
| [`greenfield-architecture`](./skills/greenfield-architecture/) | Manual-only (`/greenfield-architecture`) clean-slate architecture design skill from first principles, with optional gap & migration mapping for existing codebases. | `npx skills add FinleyGe/skills --skill greenfield-architecture` |
| [`lark-skills`](./skills/lark-skills/) | Single lightweight dynamic loader skill for Feishu / Lark (`lark-cli`). | `npx skills add FinleyGe/skills --skill lark-skills` |
| [`one-page-rfc`](./skills/one-page-rfc/) | Write a brief one-page RFC after a decision is made, for teammate alignment or fast leader review (Markdown default, customizable format). | `npx skills add FinleyGe/skills --skill one-page-rfc` |

## Installation

Install interactively (choose specific skills or all):

```sh
npx skills add FinleyGe/skills
```

Install globally (user-level instead of project-level):

```sh
npx skills add FinleyGe/skills -g
```

Install specific skill(s) directly:

```sh
npx skills add FinleyGe/skills --skill lark-skills
```

List available skills in this repository without installing:

```sh
npx skills add FinleyGe/skills --list
```

## Structure

Each skill lives in its own directory under `skills/` with a `SKILL.md` file whose frontmatter `name` matches the directory name:

```text
skills/
└── <skill-name>/
    ├── SKILL.md
    ├── README.md        # optional
    └── references/      # optional
```

> Do not place a `SKILL.md` at the repository root — `npx skills add` stops scanning `skills/` when a root `SKILL.md` is present.
