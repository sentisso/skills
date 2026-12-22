# sentisso skills

Agent skills, installable with the [`skills`](https://github.com/vercel-labs/skills) CLI.

```bash
npx skills add sentisso/skills                        # pick from the list
npx skills add sentisso/skills --list                 # list without installing
npx skills add sentisso/skills --skill code-comments  # install one skill
```

Add `-g` to install for your user instead of the current project.

## Skills

### Code quality

- [`ponytail`](skills/ponytail/SKILL.md) - Pushes the agent to the simplest solution that works.
- [`code-comments`](skills/code-comments/SKILL.md) - Decides whether a code comment or docstring should exist and what it may contain.
- [`review-code-comments`](skills/review-code-comments/SKILL.md) - Reviews and fixes comments changed on the current branch. Requires `code-comments`.

### Writing

- [`writing-pr-description`](skills/writing-pr-description/SKILL.md) - Writes, updates and shortens pull request descriptions.
- [`show-me`](skills/show-me/SKILL.md) - Explains the current topic with diagrams, code sketches or HTML.
- [`adhd-reply-style`](skills/adhd-reply-style/SKILL.md) - Reply shape and plain-language rules for a reader with ADHD. Invoke it with `/adhd-reply-style`.

### Design

- [`create-design-md`](skills/create-design-md/SKILL.md) - Documents a project's design system in a `DESIGN.md`.

### Environment

- [`blocked-network-requests`](skills/blocked-network-requests/SKILL.md) - Handles network requests rejected by a sandbox's outbound allow list.

## Agents

The `skills` CLI does not install agents. Copy these by hand.

- [`agents/senior-software-engineer.md`](agents/senior-software-engineer.md) - Senior software engineering and agentic development consultant. Architecture review, design partnering, agent/skill/workflow design, code review. Correctness and maintainability first.
