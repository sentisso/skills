# Sandbox kits — our setup

Kits in this folder substitute the global agent configs that would otherwise live in `~/`
(sandboxes do not inherit host dotfiles). Every project reuses them:
`sbx run <agent> --kit <kit-dir>`. One kit per agent:

- Claude code: `claude/`
- pi: `pi/`

Division of documentation:

- **[../../sbx-README.md](../../sbx-README.md)** — general Docker Sandboxes documentation:
  docs snapshot plus our findings, corrections and empirically verified gotchas. Check its
  §8 before fighting any weird sandbox behavior.
- **this file** — our kit setup common to all agents: conventions, recurring workflows, hints.
- **`<kit>/README.md`** — the agent-specific setup.

## Conventions

A kit takes one of two shapes. **Which one depends on whether an upstream sandbox kit exists
for the agent** — if it does, we layer on it and let it own the image, entrypoint and auth;
if it does not, we build the agent ourselves.

**`kind: sandbox` — a custom agent, when no upstream kit exists** (`claude/`):

```
<kit>/
├── spec.yaml          # kit definition; also the one visible place listing marketplaces/plugins
├── template/          # Dockerfile for the kit's image, extending the matching
│                      #   docker/sandbox-templates variant; loaded locally, no registry
└── files/home/        # static dotfiles injected into /home/agent/
```

- **Why custom agents:** static agent config in `files/home/` survives creation — for
  built-in agents the runtime re-seeds settings over kit files (sbx-README §8). The price:
  each kit redeclares its auth wiring, carries the onboarding keys the seed would have
  provided, and sticks to API-key auth (OAuth-via-proxy unverified for custom agents).

**`kind: mixin` — a thin config layer over an upstream kit, when one exists** (`pi/`, over
`docker.io/sbx/pi-kit:latest`):

```
<kit>/
├── spec.yaml          # requires.agent + permissions + setup; no `sandbox:` block
└── files/home/        # optional; pi/ ships none — it clones its config instead
```

- **Why a mixin:** upstream owns the image, entrypoint and auth wiring, so the agent and its
  auth stay current with no action from us, and proxy-managed OAuth works out of the box.
  Run it with two `--kit` flags — the upstream sandbox kit, then our mixin.
- **Duplicate nothing from the base kit.** Deny wins across composed kits, and a credential
  declared in both raises a "defined in both" error.
- Constraints: no `sandbox:` block (so no entrypoint flags, no custom image),
  `agentInstructions` is `content`-only, and `requires: {agent: <name>}` pins the base agent
  — composing onto another is a composition error.

**Both shapes:**

- **Template vs. kit split:** environment tooling (compilers, version managers, PATH fixes)
  is baked into `template/Dockerfile`; configuration and anything the agent binary manages
  itself (plugins) lives in the kit.
- **Naming:** custom images are `<agent>-sbx-base:vN`, referenced fully qualified in
  `spec.yaml` (`docker.io/library/…` — the store normalizes names). A mixin has no image
  of its own; its `name` is `<agent>-config`.
- **Startup commands:** always-safe/idempotent ones first — a failing startup command aborts
  the rest (sbx-README §8).
- **Schema version:** `claude/` is on kit spec v1, which still loads through the legacy
  path. New kits are written on v2 — the loader forks on `schemaVersion` and a v2 spec
  rejects v1 field names at decode, so a kit stays wholly on one grammar. Rename map in
  sbx-README §6.

## Recurring workflows

**Run / re-attach** — use the launchers in [`bin/`](bin/) (see below); the long form is:

```bash
sbx run <kit-dir>                            # create (kind: sandbox)
sbx run <upstream-kit-ref> --kit <kit-dir>   # create (kind: mixin)
sbx run --name <sandbox>                     # re-attach (kit args are refused here)
```

The **sandbox kit is the positional argument**; `--kit` takes mixins only. Passing a sandbox
kit through `--kit` still works but is deprecated and warns. The sandbox name defaults to
`<agent>-<workdir basename>`.

**A kit applies only at creation, so create and re-attach are different commands.** Locally,
a second create for the same workspace is an error, not a prompt (`sandbox '<name>' already
exists…`; the reuse prompt is `--cloud`-only, as is `--new`). Re-attach with
`sbx run --name <sandbox>` and no kit argument, or pass `--name <other>` to create a second
sandbox for the same workspace. The launchers pick the right form automatically.

**Change a kit** — a kit applies only at sandbox creation:

```bash
sbx kit validate <kit-dir>       # authoritative; expect the known v1-auth warnings for claude/
sbx rm <sandbox> && sbx run <kit-dir>
```

`sbx kit add` is not a shortcut here: it rejects any kit declaring static files,
`setup.startup` or `setup.files` — which both of ours do. Recreate.

**Change a template** — rebuild and re-load, then recreate the sandbox. Loaded templates are
per-machine: repeat on every host, and after base-image updates:

```bash
docker build -t <agent>-sbx-base:vN <kit-dir>/template/
docker save <agent>-sbx-base:vN -o /tmp/t.tar
sbx template load /tmp/t.tar && rm /tmp/t.tar
```

## Launchers (`bin/`)

`bin/` holds one executable per agent, `<agent>-sbx`, that starts that agent sandboxed in the
current working directory. The folder is on `PATH`:

```bash
cd ~/my-project
pi-sbx                        # sandboxed pi, workspace = cwd (creates or re-attaches)
claude-sbx                    # sandboxed Claude Code, workspace = cwd
claude-sbx . ~/docs:ro        # extra read-only workspace
pi-sbx --name pi-review       # second sandbox for the same workspace
pi-sbx -- "fix the build"     # args after -- go to the agent
```

Each script resolves its kit relative to its own location (symlink-safe) and forwards every
argument to `sbx run` verbatim, so all `sbx run` flags remain available. `pi-sbx` takes the
upstream base kit from `$PI_BASE_KIT` (default `docker.io/sbx/pi-kit:latest`).

**Create vs. re-attach is handled for you.** Before building the create command, a launcher
looks up the target workspace (first positional argument, else cwd) in `sbx ls --json`; if a
sandbox with that agent already owns it, the launcher re-attaches with
`sbx run --name <sandbox>` and drops the kit and workspace positionals, which that form
refuses. It says so on stderr. Passing `--name`, `--new` or `--cloud` turns the lookup off and
hands the arguments straight to `sbx run`.

The launchers are Python (stdlib only) and each is a docstring plus one call. The shared logic
is [`sbx_launch.py`](sbx_launch.py) with the check in
[`test_sbx_launch.py`](test_sbx_launch.py) (`./test_sbx_launch.py`, a traceback means
failure) — both sit one level up because everything in `bin/` is on `PATH`.

Its `VALUE_FLAGS` set is what keeps a flag value like `--env-file ./env` from being read as a
workspace path: `sbx run` flags we do not own are opaque, so their arity has to be listed.
Extend it when `sbx run` gains a value-taking flag. (`argparse` cannot replace this — it
guesses the arity of unknown flags wrong, eats the `--` separator, and loses argument order.)

**Add a launcher when you add a kit** — copy the closest existing one, keep the
`<agent>-sbx` name, `chmod +x`, and pass the sandbox agent name plus the creation arguments
to `run()`. The agent name is the kit's `name` for `kind: sandbox` (`claude-sbx`) and
`requires.agent` for a mixin (`pi`) — it is the `AGENT` column in `sbx ls`.

## Hints

- Debug loop: install/startup output is not retained — `sbx rm` + `sbx run` to iterate,
  `sbx policy log` for blocked/auth-injected requests, `sbx exec <sandbox> -- <cmd>` for
  live state.
- New network hosts: plain-download hosts go in the network allow-list only, never in
  credential injection (`serviceDomains` in v1, `credentials[].apiKey.inject` in v2) —
  auth headers on a request that should not carry them corrupt downloads (sbx-README §8).
- Early Access: schema moves between releases — trust `sbx kit validate` /
  `sbx kit inspect --json` over any written docs, then update sbx-README.md and this file.
