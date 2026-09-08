# claude-sbx — sandboxed Claude Code kit

A custom Docker Sandboxes agent kit (`kind: sandbox`, agent name **`claude-sbx`**) that runs
Claude Code preconfigured with the user-level defaults that would otherwise live in host
`~/.claude` (which sandboxes do NOT inherit). Two parts:

- **`spec.yaml` + `files/`** — the kit: auth wiring, network allow-list, static
  `/home/agent/.claude/` config, plugin installs.
- **`template/Dockerfile`** — the image the kit runs on (`claude-sbx-base:v1`), extending
  `docker/sandbox-templates:claude-code-docker`.

Shared conventions and recurring workflows for all our kits: [../README.md](../README.md).
Platform behavior and verified gotchas: [../../../sbx-README.md](../../../sbx-README.md) §8.
Keep this file current when the kit's contents change.

## Layout

```
claude/
├── spec.yaml                     # kit definition (schemaVersion "1", kind: sandbox)
├── template/Dockerfile           # custom template image
└── files/home/.claude/           # injected into /home/agent/.claude/
    ├── settings.json             # user defaults + onboarding keys (see below)
    └── skills/                   # user-level skills
```

## Template image

Baked into `template/Dockerfile`:

| What | Why / notes |
| --- | --- |
| `/home/agent/.local/bin` prepended to PATH in `/etc/environment` | `claude` lives in `~/.local/bin`, which is off the startup-executor PATH — bare `claude` in `commands.startup` would not resolve without this. |
| nvm v0.40.5 (`/home/agent/.nvm`) | It's a shell function sourced from `~/.bashrc` — NOT available to `commands.startup` (no shell), nor are nvm-installed node versions on the startup PATH. For startup use, wrap: `["bash", "-lc", "..."]`. |

The base image already ships `claude` preinstalled (`/home/agent/.local/bin/claude`), Node.js,
Python, Go, Git, and a full inner Docker Engine (`-docker` variant).

Build + load (see [../README.md](../README.md) for the loop's caveats):

```bash
docker build -t claude-sbx-base:v1 template/
docker save claude-sbx-base:v1 -o /tmp/claude-sbx-base.tar
sbx template load /tmp/claude-sbx-base.tar && rm /tmp/claude-sbx-base.tar
```

## Running

```bash
claude-sbx                                 # launcher: create OR re-attach, workspace = cwd
sbx run <path-to-this-dir>                 # long form (the kit is the positional argument)
sbx rm <sandbox> && claude-sbx             # pick up kit changes
```

`claude-sbx` is the launcher in [`../bin/`](../bin/); it forwards its arguments to `sbx run`.

## Auth

Anthropic wiring copied from the built-in `claude` kit: `api.anthropic.com` /
`console.anthropic.com` are proxy-authenticated service domains (`x-api-key`). Either set the key on
the host via `sbx secret set -g anthropic` or `ANTHROPIC_API_KEY` in the host shell or login inside the running Claude Code sandbox (can login via subscription).

## What's inside (keep current)

**settings.json** (static — safe here because custom agents get no settings seed; see the
seeding gotcha in [../README.md](../README.md)):
- `model: opus[1m]`, `effortLevel: high`, `alwaysThinkingEnabled: true`, fullscreen TUI
- `env`: `ENABLE_TOOL_SEARCH=true`, telemetry off
- The four onboarding keys the runtime would otherwise seed (`skipDangerousModePermissionPrompt`,
  `defaultMode: bypassPermissions`, `bypassPermissionsModeAccepted`, `themeId`) — without them
  the non-interactive `claude --dangerously-skip-permissions` entrypoint hits first-run prompts.

**Skills** (`files/home/.claude/skills/`): caveman, caveman-commit, caveman-help,
caveman-review, plannotator-compound.

**Marketplaces + plugins** (installed by `commands.startup`, so the set is visible/editable in
one place in `spec.yaml`):
- `anthropics/claude-plugins-official` → code-simplifier, slack (needs Slack auth to connect)
- `warpdotdev/claude-code-warp` → warp

**Network allow-list** (`caps.network.allow`): claude.com, the GitHub hosts the plugin
marketplace clones need, and registry.npmjs.org (plugin node deps).

## Kit-specific notes

- On a **brand-new** sandbox the plugin installs may finish ~20–30 s after Claude opens
  (startup doesn't gate the entrypoint) — plugins are present from the next session. Bake the
  plugin cache into `files/home/.claude/plugins/` if first-launch presence is ever required.
- Interactive OAuth via the proxy is unverified for this kit — use the API-key path above.
