# Sandbox kits

Sandboxes do not inherit host dotfiles, so the kits in this folder carry the agent
configuration that would otherwise live in `~/`. Every project reuses them. One kit per agent:

| Agent       | Kit       | Shape                                                                    |
| ----------- | --------- | ------------------------------------------------------------------------ |
| Claude Code | `claude/` | `kind: sandbox`                                                          |
| pi          | `pi/`     | `kind: sandbox`, a copy of `docker.io/sbx/pi-kit:latest` plus our config |

Related documentation:

- [`../../sbx-README.md`](../../sbx-README.md) — Docker Sandboxes reference with our
  corrections and verified gotchas. Read §8 before debugging odd sandbox behaviour.
- `<kit>/README.md` — the agent-specific setup.
- this file — conventions and workflows shared by both kits.

## Kit shapes

Both of our agent kits are `kind: sandbox`, so we own the image and the entrypoint. Where an
upstream sandbox kit exists (pi), ours copies its auth wiring and network rules and adds our
config. A mixin layered on upstream would keep those current on its own, but cannot change the
entrypoint or the image. Mixins are for project and group additions.

### `kind: sandbox`

```
<kit>/
├── spec.yaml          # kit definition; also the one visible place listing marketplaces/plugins
├── template/          # Dockerfile for the kit's image, extending the matching
│                      #   docker/sandbox-templates variant; loaded locally, no registry
└── files/home/        # static dotfiles injected into /home/agent/
```

Static config in `files/home/` survives creation. For built-in agents the runtime re-seeds
settings over kit files instead (sbx-README §8). The cost of a custom agent: the kit declares
its own auth wiring and carries the onboarding keys the seed would have provided. `pi/` copies
upstream's `credentials` block, OAuth included, and model calls work through it.

### `kind: mixin`

```
<kit>/
├── spec.yaml          # requires.agent + permissions + setup; no `sandbox:` block
└── files/home/        # optional
```

The sandbox kit owns the image, entrypoint and auth wiring. Run a mixin with two kit references,
the sandbox kit and then the mixin.

Declare nothing the base kit already declares. Deny wins across composed kits, and a
credential declared in both raises a "defined in both" error.

Constraints:

- No `sandbox:` block, so no entrypoint flags and no custom image.
- `agentInstructions` takes `content` only.
- `requires: {agent: <name>}` pins the base agent; composing onto another agent fails. It is
  optional — omit it and the mixin composes onto any agent.

Extra capability for one project belongs in a **project-local mixin** in that repo, not in
these kits — `<project>/.sbx/<name>/spec.yaml`, `kind: mixin`, no `requires:`, composed
alongside ours because `--kit` is repeatable:

```bash
pi-sbx --kit ./.sbx/net/                  # ours allows A, the project's also allows B
sbx kit add pi-<project> ./.sbx/net/      # or widen an existing sandbox, no full recreate
```

`permissions.network.allow` merges additively across composed kits (deny still wins), and a
mixin declaring only `permissions`/`environment.variables`/`setup.install` is one `sbx kit add`
accepts. Details in sbx-README §6.

A mixin shared by a group of projects lives above them, `<group>/.sbx/spec.yaml`, and each project's
`sbxenv.yaml` names it as `../.sbx` — an explicit relative kit source resolves against the directory
of the file declaring it. The group's `permissions.network.allow` and `environment.variables` go
there, so a new project inherits both by adding one `kits:` line:

```yaml
kits:
    - /home/asd/.config/allagents/skills/sbx/pi
    - ../.sbx
```

Give that mixin no `requires:`, so it composes under any agent launcher. Env values in it are
literal and fixed at sandbox creation; the routes for values that come from elsewhere are in
sbx-README §7.

No kit can mount a host path. Extra workspaces are positional arguments — `pi-sbx . ~/shared:ro`,
which the launchers pass straight through — or an `sbxenv.yaml`, which declares the agent, its
mixins and `additionalWorkspaces:` in one checked-in file (sbx-README §6). There the sandbox kit
is the first `kits:` entry rather than the positional, since `agent:` takes a built-in name:

```yaml
agent: pi
kits:
    - /home/asd/.config/allagents/skills/sbx/pi
```

### Both shapes

- **Template against kit:** environment tooling such as compilers, version managers and PATH
  fixes belongs in `template/Dockerfile`. Configuration and anything the agent binary manages
  itself, such as plugins, belongs in the kit. A mixin has no template, so tooling it needs goes
  into `setup.install` as root and pays for it once per sandbox creation.
- **Naming:** custom images are `<agent>-sbx-base:vN`, referenced fully qualified in
  `spec.yaml` as `docker.io/library/…` because the store normalizes names. A mixin has no
  image and its `name` is `<agent>-config`.
- **Startup commands:** put the always-safe, idempotent ones first. A failing startup command
  aborts the rest (sbx-README §8).
- **Schema version:** `claude/` is on kit spec v1 and loads through the legacy path. Write new
  kits on v2. The loader forks on `schemaVersion` and a v2 spec rejects v1 field names at
  decode, so a kit stays wholly on one grammar. Rename map in sbx-README §6.

## Running a kit

Use the launchers in [`bin/`](bin/). The long forms:

```bash
sbx run <kit-dir>                            # create (kind: sandbox)
sbx run <sandbox-kit> --kit <mixin-dir>      # create with a mixin
sbx run --name <sandbox>                     # re-attach, without kit arguments
```

The sandbox kit is the positional argument and `--kit` takes mixins only. A sandbox kit passed
through `--kit` still works and warns that it is deprecated. The sandbox name defaults to
`<agent>-<workdir basename>`.

One sandbox per agent per workspace. A second create fails with `sandbox '<name>' already
exists…`, since the reuse prompt and `--new` are `--cloud`-only. Re-attach by name, or pass
`--name <other>` to get a second sandbox for the workspace.

## Changing a kit or template

A kit applies at sandbox creation, so a changed kit reaches a sandbox only through
`sbx rm`:

```bash
sbx kit validate <kit-dir>       # authoritative; expect the known v1-auth warnings for claude/
sbx rm <sandbox> && sbx run <kit-dir>
```

`sbx kit add` is no shortcut. It rejects any kit declaring static files, `setup.startup` or
`setup.files`, which both of ours do.

Loaded templates are per-machine. Rebuild and re-load on every host, and after base-image
updates, then recreate the sandbox:

```bash
docker build -t <agent>-sbx-base:vN <kit-dir>/template/
docker save <agent>-sbx-base:vN -o /tmp/t.tar
sbx template load /tmp/t.tar && rm /tmp/t.tar
```

## Launchers

`bin/` is on `PATH` and holds one executable per agent, `<agent>-sbx`, which starts that agent
sandboxed in the current directory:

```bash
cd ~/my-project
pi-sbx                        # sandboxed pi, workspace = cwd
claude-sbx                    # sandboxed Claude Code, workspace = cwd
claude-sbx . ~/docs:ro        # extra read-only workspace
pi-sbx --name pi-review       # second sandbox for the same workspace
pi-sbx -- "fix the build"     # args after -- go to the agent
```

Each launcher resolves its kit from its own location through symlinks and forwards its
arguments to `sbx run`, so every `sbx run` flag stays available.

A launcher chooses between creating and re-attaching. It resolves the target workspace, the
first positional argument or else the current directory, and looks it up in `sbx ls --json`.
When a sandbox of that agent owns the workspace, the launcher runs `sbx run --name <sandbox>`
without the kit and workspace arguments that this form refuses, and says so on stderr.
`--name`, `--new` and `--cloud` skip the lookup.

`dsbx` runs `./sbxenv.yaml` instead of a fixed kit, through `sbx env run`:

```bash
cd /path/to/company
dsbx                          # agent starts in the current directory
dsbx project-a                # agent starts in ./project-a (relative or absolute)
dsbx project-a -- -d          # args after -- go to `sbx env run`
dsbx --help
```

It passes the directory to the sandbox as `AGENT_WORKING_DIR`, which an agent kit's entrypoint
changes into (the pi kit's `pi-start` does). `sbx env run` has no flag for an env value, so
`dsbx` writes a one-line `env:` layer to `~/.cache/dsbx/` and passes it as a second `sbxenv.yaml`
path. The directory must sit inside the environment's workspace, which mounts at the same path in
the sandbox. A running agent keeps its directory when re-attached to; exit it before switching.

A launcher exports `HERDR_AGENT` (unless already set) on the host `sbx` process, so herdr
applies the agent's screen manifest. `dsbx` takes the value from the `agent:` key of
`sbxenv.yaml`. Setting it in a kit or in `env:` of `sbxenv.yaml` does not work: those reach only
the sandbox, which herdr cannot see.

The launchers are Python on the standard library. Each `<agent>-sbx` is a docstring and one
`run()` call; the shared logic and its check live outside `bin/`, which is on `PATH`. `dsbx`
shares nothing with them and holds its own logic. Run the checks with `./tests/test_sbx_launch.py` and
`./tests/test_dsbx.py`, where a traceback means failure.

`VALUE_FLAGS` in `sbx_launch.py` records which `sbx run` flags take a separate value, which is
what keeps a value like `--env-file ./env` from being read as a workspace path. Extend it when
`sbx run` gains a value-taking flag. `argparse` cannot do this job: it guesses the arity of
unknown flags, consumes the `--` separator and loses argument order. `dsbx` does use `argparse`,
for its own arguments only: everything after `--` bypasses it.

**Add a launcher when you add a kit.** Copy the closest existing one, keep the `<agent>-sbx`
name, `chmod +x` it, and pass the agent name, the creation arguments and the herdr manifest name
to `run()`. The agent name is the kit's `name` for `kind: sandbox` and `requires.agent` for a
mixin, and it is the AGENT column in `sbx ls`. The herdr manifest name is the agent binary herdr
knows (`pi`, `claude`).

Files:

- [`bin/pi-sbx`](bin/pi-sbx), [`bin/claude-sbx`](bin/claude-sbx), [`bin/dsbx`](bin/dsbx) — the launchers.
- [`sbx_launch.py`](sbx_launch.py) — workspace lookup, argument split, command construction.
- [`tests/test_sbx_launch.py`](test_sbx_launch.py) — assert-based check for that module.
- [`tests/test_dsbx.py`](test_dsbx.py) — assert-based check for `bin/dsbx`.

## Debugging

- Install and startup output is not retained. Iterate with `sbx rm` and `sbx run`, read
  `sbx policy log` for blocked and auth-injected requests, and inspect live state with
  `sbx exec <sandbox> -- <cmd>`.
- Plain-download hosts belong in the network allow-list only, never in credential injection
  (`serviceDomains` in v1, `credentials[].apiKey.inject` in v2). Auth headers on a request
  that should not carry them corrupt downloads (sbx-README §8).
- The Early Access schema moves between releases. Trust `sbx kit validate` and
  `sbx kit inspect --json` over any written docs, then update sbx-README.md and this file.
