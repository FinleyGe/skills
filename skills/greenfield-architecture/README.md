# greenfield-architecture

Manual-only (`/greenfield-architecture`) skill for designing a clean-slate system architecture from first principles—unanchored by legacy constraints—and optionally mapping an evolution path against an existing codebase.

- **User-invoked only** (`disable-model-invocation: true`): never auto-triggers during normal coding turns.
- **Read-only by default**: outputs an architecture proposal without modifying source files unless explicitly requested afterward.

## Installation

Using [`skills`](https://github.com/vercel-labs/skills):

```sh
# Install into the current project
npx skills add FinleyGe/skills --skill greenfield-architecture

# Install globally (user-level)
npx skills add FinleyGe/skills --skill greenfield-architecture -g
```
