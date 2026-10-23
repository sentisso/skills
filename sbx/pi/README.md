# pi — sandboxed pi kit

A Docker Sandboxes **sandbox kit** (`kind: sandbox`, name **`pi`**) that runs pi with the
user-level configuration a sandbox does not inherit from host `~/.pi`, plus the extra CLI
tooling pi expects on `PATH`. A `spec.yaml`, a `template/` image and a small `files/` tree.

It is a copy of the official pi kit, `docker.io/sbx/pi-kit:latest`
([source](https://github.com/docker/sbx-kits-contrib/tree/main/pi)), with our config on top.
Owning the sandbox kit gives us the entrypoint and the image:

- **Entrypoint `pi-start`** starts pi in `$AGENT_WORKING_DIR` when set, else in the workspace
  root, and passes `--approve` (see [Working directory](#working-directory)).
- **Template image `pi-sbx-base:v1`** extends upstream's `docker.io/sbx/pi-image:latest` and
  bakes in the build tooling (see [Template image](#template-image)).

Copied verbatim from upstream: the image's base, the Anthropic `credentials` block (API key and
OAuth), the `api.anthropic.com`, `registry.npmjs.org` and `platform.claude.com:443` network
rules, and the npm proxy step in `setup.install`. **Upstream changes do not reach this kit on
their own.** When upstream's kit changes, diff it against ours with
`sbx kit inspect docker.io/sbx/pi-kit:latest --json` and copy the changes over.

Shared conventions and recurring workflows for all our kits: [../README.md](../README.md).
Platform behavior and verified gotchas: [../../../sbx-README.md](../../../sbx-README.md) §8.
The host-side pi setup this mirrors: [../../../agents/pi/README.md](../../../agents/pi/README.md).
Keep this file current when the kit's contents change.

## Running

```bash
sbx secret set github --command 'gh auth token'
pi-sbx                              # workspace = cwd
sbx run ./skills/sbx/pi/            # long form
```

`pi-sbx` is the launcher in [`../bin/`](../bin/); it forwards its arguments to `sbx run`.
Re-attach later by sandbox name alone (`sbx run --name <sandbox>`). The template image must be
loaded first, see [Template image](#template-image).

In an `sbxenv.yaml` the kit is the first `kits:` entry, with `agent: pi`:

```yaml
agent: pi
kits:
    - /home/asd/.config/allagents/skills/sbx/pi/
```

## Template image

`template/Dockerfile` extends `docker.io/sbx/pi-image:latest` (`shell-docker` + `fd-find` + pi
from npm) and adds `build-essential`, `libsecret-1-0`, `netcat-openbsd`, `@ast-grep/cli`,
corepack with its yarn/pnpm shims, nvm, and the `pi-start` entrypoint script. Build and load it
once per host, and again after changing the Dockerfile or to pick up a newer base image:

```bash
docker pull docker.io/sbx/pi-image:latest
docker build -t pi-sbx-base:v1 template/
docker save pi-sbx-base:v1 -o /tmp/pi-sbx-base.tar
sbx template load /tmp/pi-sbx-base.tar && rm /tmp/pi-sbx-base.tar
```

A rebuilt image reaches only sandboxes created after it; existing ones keep their image.

**pi itself is not pinned by the image.** `setup.install` runs
`npm i -g @earendil-works/pi-coding-agent@latest`, so every new sandbox gets the latest pi
regardless of when the image was built. An existing sandbox keeps the version it was created
with; see [Updating an existing sandbox](#updating-an-existing-sandbox).

## Updating an existing sandbox

Most things update in place. Afterwards exit pi and re-attach (`sbx run --name <sandbox>`) so
it restarts.

| What | How |
|---|---|
| pi | `sbx exec <sandbox> -- npm i -g @earendil-works/pi-coding-agent@latest` |
| Config | Push `~/.pi`, then `sbx exec <sandbox> -- git -C /home/agent/.pi pull` |
| Extensions | Update config, then restart pi; it installs missing `packages` on startup |
| Skills | Push, then `sbx exec <sandbox> -- git -C /home/agent/.skills pull` |
| New skill link | `sbx exec <sandbox> -- ln -sfn /home/agent/.skills/skills/<name> /home/agent/.pi/agent/skills/` |
| serena | `sbx exec <sandbox> -- uv tool upgrade serena-agent` |
| apt / npm tools | `sbx exec <sandbox> -- sudo apt-get install …` or `npm i -g …` |
| Kit env vars, network allows, `setup.install` | `sbx kit add <sandbox> ./mixin/` |
| Published port | `sbx ports <sandbox> --publish <host>:<container>` |

Run `npm i -g` through a plain `sbx exec`, not `bash -c`: in a bash shell, nvm unsets
`NPM_CONFIG_PREFIX` and the global install hits root-owned `/usr/lib/node_modules`.

Recreate the sandbox for a rebuilt template image, for changes to `files/`, `setup.files` or
`setup.startup`, and to remove a kit.

## Working directory

The workspace root is the sandbox's working directory and is fixed at creation. `pi-start`
changes into `$AGENT_WORKING_DIR` before starting pi, so one sandbox mounted on a parent folder
can start pi in any project below it. `dsbx` (see [../README.md](../README.md#launchers)) sets
the variable from its first argument; `sbx env run` applies it to each new agent session without
recreating the sandbox:

```yaml
name: pi-company
agent: pi
kits:
    - /home/asd/.config/allagents/skills/sbx/pi/
workspace: .
```

```bash
cd /path/to/company && dsbx project-a
```

A running pi keeps its directory when re-attached to; exit pi before switching projects. Kit
`environment.variables` cannot do this job, since they are fixed at creation.

`pi-start` also passes `--approve`, which trusts project-local files for the run, so pi does not
prompt for trust in whichever directory it starts in.

## Config source

Config reaches the sandbox by **cloning `~/.pi` itself** (`sentisso/pi`, branch `master`),
which is already a git repo of exactly the configurable surface — sessions, caches,
`auth.json` and `npm/` are gitignored. One source of truth, instead of a copy under `files/`
that drifts.

Consequence: **the sandbox reflects the last commit of `~/.pi`, not the working tree.**
Uncommitted or untracked host changes are invisible to it. Commit before recreating a
sandbox if you want them there.

What the clone brings: core `agent/` config (`settings.json`, `subagents.json`,
`pi-statusline.json`, `zentui.json`), both local extensions (`prompt-customizer`,
`skill-tool`), `extensions/pi-permission-system/config.json`, `agents/`, `reminders/`,
`system/` and `docs/`.

What it deliberately leaves out:

- **Extensions.** `agent/npm/` is gitignored. pi auto-installs everything in
  `settings.json` → `packages` on startup, which is what the `registry.npmjs.org` rule is for. First launch pays a one-time install of ~15 packages, and pi's TUI waits
  on it.
- **`auth.json`.** Gitignored, and the engine writes it at sandbox start anyway (see below).
- **Sessions, caches, `models-store.json`, logs.** Host-local state.

The sandbox runs the shipped config as-is — there are no per-sandbox edits.

## Skills

`~/.pi/agent/skills` holds no committed content, so skills come from their own repo:
`setup.install` clones `sentisso/skills` to `/home/agent/.skills` and symlinks the wanted ones
into `/home/agent/.pi/agent/skills/`. Currently linked: **code-comments**. Add another by
appending its directory name to the loop's `for skill in …` list.

pi resolves symlinks under its skills directories, so the link is enough — no copy. The clone
must stay outside `/home/agent/.pi`, which the pi config clone needs empty, and both steps run
after it for that reason.

**A linked skill has to be committed and pushed** under the repo's `skills/` directory — the
sandbox only ever sees the last pushed commit of `main`.

Static files under `files/` cannot carry a skill instead: the kit loader materializes every
symlink as a copy, rejects any that leaves the kit directory, and rejects directory symlinks
outright ([../../../sbx-README.md](../../../sbx-README.md) §6).

Verify with `sbx exec <sandbox> -- head -3 /home/agent/.pi/agent/skills/code-comments/SKILL.md`.

## Extra tooling

The template image installs `@ast-grep/cli` globally, giving pi the `ast-grep` / `sg` binary
for structural search and rewrite. It installs as user `agent`: `NPM_CONFIG_PREFIX`
(`/usr/local/share/npm-global`, already on `PATH`) is agent-owned, so no root is needed, and
installing as root would leave a root-owned tree.

Verify with `sbx exec <sandbox> -- ast-grep --version`.

`setup.install` installs [serena](https://oraios.github.io/serena/) with
`uv tool install -p 3.13 serena-agent` as user `1000`, putting `serena`, `serena-agent` and
`serena-hooks` in `~/.local/bin`, which is on the agent's `PATH`. The image's own Python is
3.14, so uv downloads a 3.13 build from `github.com`, which redirects to
`release-assets.githubusercontent.com`. Packages come from `pypi.org` and
`files.pythonhosted.org`. All three hosts are in `permissions.network.allow`.

Verify with `sbx exec <sandbox> -- serena --help`.

The template image also adds **`build-essential`**, **`libsecret-1-0`** and
**`netcat-openbsd`** as root.
`build-essential` is there because some `packages` entries build native addons from
source: the base image carries `make`, `python3` and Ubuntu's `node-gyp`, but no compiler.
Concretely: `@plannotator/pi-extension` depends on `@plannotator/webtui`, which depends on
`node-pty`, whose npm tarball ships prebuilds for darwin and win32 only — on linux-x64 it
always falls through to `node-gyp rebuild`. Without a compiler that ends in
`make: g++: No such file or directory`, npm exits 1, and pi's startup install fails as a
whole rather than losing the one extension.

`libsecret-1-0` provides `libsecret-1.so.0`, which **keytar** dlopens at require time. MCP
servers that store credentials in the OS keyring — the Azure DevOps MCP server among them —
depend on keytar, and without the library the server dies while loading rather than on auth,
so the failure reads as a broken token. The base image ships no libsecret; nothing else in
the kit needs it, and `libsecret-1-0` is the runtime library only, not the `-dev` headers.

Verify with `sbx exec <sandbox> -- ldconfig -p | grep libsecret`.

`netcat-openbsd` supplies `nc -X connect`, used by the ssh config below.

`permissions.network.allow` opens `archive.ubuntu.com:80`, `security.ubuntu.com:80` and
`download.docker.com:443` so the agent can still `apt-get install` inside the sandbox: the base
image's apt sources are plain http, and `apt-get update` reads the Docker repo alongside them.

Verify with `sbx exec <sandbox> -- g++ --version`.

## JavaScript toolchain

The base image ships node 22 and npm only. The template image adds the rest, as user `agent`:

- **corepack from npm, then `corepack enable --install-directory /usr/local/share/npm-global/bin`**,
  putting `yarn`, `yarnpkg`, `pnpm` and `pnpx` shims on `PATH`. They resolve the version from the
  project's `packageManager` field and download it on first use, so nothing is pinned here. The
  image's own corepack (0.24.0, from Ubuntu's node package) is too old — it looks for pnpm's
  pre-11 `bin/pnpm.cjs` layout and dies with `MODULE_NOT_FOUND` on any current pnpm, so the newer
  corepack must shadow it. Its `EBADENGINE` warning against node 22.22.1 is cosmetic. Downloads
  come from `registry.yarnpkg.com` (yarn classic) and `registry.npmjs.org` (pnpm).
- **nvm**, via its own installer. `setup.install` appends two lines to
  `/etc/sandbox-persistent.sh` at creation, where `sbx env` also writes. Node builds come from
  `nodejs.org`.

Verify with `sbx exec <sandbox> -- bash -c 'pnpm -v; yarn -v; nvm --version'`.

Two things about those two lines, since the installer cannot supply either:

- **`~/.bashrc` is the wrong file here.** pi's bash tool spawns `bash --noprofile --norc`
  (a persistent session per pi session), so the installer's `~/.bashrc` block never runs.
  `/etc/sandbox-persistent.sh` does, because pi's own environment carries
  `BASH_ENV=/etc/sandbox-persistent.sh` — see [../../../sbx-README.md](../../../sbx-README.md) §8.
  It is appended rather than written so `sbx env` entries survive.
- **`unset NPM_CONFIG_PREFIX`.** nvm refuses to run at all while that variable is set, and the
  base image sets it (`/usr/local/share/npm-global`) so `npm i -g` needs no root. An nvm-installed
  node brings a user-writable prefix of its own. The cost is that `npm i -g` against the *image's*
  node now hits root-owned `/usr/lib/node_modules` — install a node with nvm first, or use `npx`.

**An nvm default alias changes what `pi` on `PATH` resolves to.** `nvm install <v>` sets that alias
on first install, and pi's bundle only runs on node 22 — under node 20 it crashes in `chunk-*.js`.
The agent pi process is unaffected (the entrypoint starts it outside any bash session), and a
`nvm use 22` in the bash session fixes the session; only re-invoking `pi` from a shell that has an
older default active hits this.

## Plannotator UI on the host

Plannotator's plan review and code review UIs are web apps served from inside the sandbox, so
they need a bound port and a host browser. Two settings make that work, and they are a pair:

- **`PLANNOTATOR_REMOTE=1`** and **`PLANNOTATOR_PORT=19432`**. Remote mode binds `0.0.0.0`
  instead of `127.0.0.1` — a loopback listener is not reachable through a published port — and
  prints the URL instead of trying to launch a browser inside the container. The port is
  pinned rather than left to remote mode's own default, which happens to be the same 19432, so
  the `ports:` entry has a fixed number to name.
- **`ports: [{container: 19432, name: plannotator}]`**, which publishes it on every path that
  creates the sandbox: `pi-sbx`, the long `sbx run` form, and `sbx env`.

**The host port is not 19432 unless you pin it.** A kit carries no host port (sbx-README §6),
so what it declares comes up ephemeral — `Published plannotator: localhost:32768 -> 19432/tcp4`.
Plannotator prints `http://localhost:19432`, the port it bound *inside* the sandbox, so read
the host side off `sbx ls` or `sbx ports <sandbox>` and use that instead.

To make the printed URL correct, pin the mapping 1:1 in whichever place creates the sandbox:

```yaml
ports:                    # sbxenv.yaml — note the field names differ from a kit's
  - sandbox: 19432
    host: 19432
```

```bash
pi-sbx -p 19432:19432                          # or the equivalent sbx run flag
sbx ports <sandbox> --publish 19432:19432      # after the fact; publishing is otherwise creation-time
```

A pinned port is exclusive: while one sandbox holds 19432, creating a second that pins it
fails with `409 Conflict: port not available` rather than falling back. That is the reason the
kit itself does not pin — every pi sandbox on the host would fight over the number.

One consequence of remote mode: plannotator's **agent terminal is off**, since it refuses to
expose a shell over a non-loopback bind by default. Set
`PLANNOTATOR_AGENT_TERMINAL_REMOTE=1` to enable it — the `node-pty` it needs is built by the
toolchain step above. Think about what that exposes before turning it on.

## Auth

Host-side and proxy-managed, entirely via the `credentials` block copied from upstream. The
engine writes sentinel tokens to `~/.pi/agent/auth.json` at sandbox start, after the clone; pi reads that
file natively (`auth.json` outranks env in pi's resolution order); the proxy swaps the
sentinel on egress to `api.anthropic.com` and refreshes against `platform.claude.com`.

This works with `@gotgenes/pi-anthropic-auth`, which is in our `packages`: the extension
activates on any access token *containing* `sk-ant-oat`, and the kit's sentinel is literally
`sk-ant-oat01-proxy-managed`, so the extension activates and applies its billing-header and
prompt shaping. It omits its own `oauth` override, so nothing fights the proxy.

**The host must actually hold an Anthropic credential.** The kit declares how to inject one;
it does not supply one. Without one, every model call returns
`401 {"type":"authentication_error","message":"x-api-key header is required"}` — the sentinel
reaches Anthropic unswapped because there is nothing to swap it for. Two ways to get one:
`sbx secret set anthropic` for an API key, or **`/login anthropic` inside the pi sandbox** for
a subscription. The second is the normal path and stays proxy-managed: the proxy intercepts
the token response from `platform.claude.com`, keeps the real tokens host-side, and leaves
only sentinels in the container. Verify with
`sbx exec <sandbox> -- sh -c 'grep -o proxy-managed /home/agent/.pi/agent/auth.json | wc -l'`
→ `2` (the file is a single line, so `grep -c` reports `1`).

**Injection needs an approved binding.** A credential is only injected once a binding
authorizes it. Creating the sandbox non-interactively (`sbx run -d`, `sbx create`) skips the
first-run approval prompt and logs `no binding authorizes anthropic — the credential was not
injected`; the sandbox comes up but cannot reach the model. Create it interactively and
approve, or write the binding into `~/.config/sbx/credentials.yaml` first.

`pi auth check` is **not** an end-to-end signal:

```bash
sbx exec <sandbox> -- pi auth check --provider anthropic --credentials --json
# {"status":"ready","provider":"anthropic","authType":"api_key","credentials":"proxy-managed"}
```

It reports `ready` whenever the sentinel is in the environment — which it always is — and says
nothing about whether the proxy can swap it. The only real check is a model call:
`sbx exec <sandbox> -- pi -p "say ok"`.

## Clone credential scope

`sbx secret set github --command 'gh auth token'` resolves your GitHub CLI token on the host,
per request. **That token is account-scoped**, so the sandboxed agent can reach every repo
your `gh` login covers — not just the config repo. This is a deliberate trade for setup
simplicity; know it before treating the sandbox as isolated from your other repos.

The kit declares no `github` credential and does not need to: `github` is a built-in
service, so the proxy injects the stored secret into its known domains (`github.com`,
`api.github.com`, `raw.githubusercontent.com`, …) once the secret exists. Our
`permissions.network.allow` only has to open `github.com:443` — an `inject` domain is never
allowed implicitly.

To narrow it, replace the `github` secret with a fine-grained read-only PAT scoped to
`sentisso/pi`:

```bash
sbx secret rm github
sbx secret set-custom --host github.com --env GITHUB_TOKEN
```

## Kit-specific notes

- **Iterating on the kit means recreating.** This kit applies only at sandbox creation:
  `sbx rm <sandbox> && sbx run ./skills/sbx/pi/`. For what updates in place, see
  [Updating an existing sandbox](#updating-an-existing-sandbox).
- **`setup.install` runs as user `1000`.** The default is root, which would leave
  `/home/agent/.pi` root-owned and unwritable by pi.
- **The base image ships `uv` without `uvx`.** `/usr/local/bin/uv` is present; a symlink named
  `uvx` does not dispatch to `uv tool run` and fails with `unrecognized subcommand`. An MCP server
  configured as `uvx <pkg>` needs `uv tool run <pkg>` or a shim script earlier on `PATH`.
- **The clone is a plain `git clone`.** `setup.install` runs once at creation, and the image
  does not create `/home/agent/.pi`, so it clones into a clean path.

## Git over SSH

`files/home/.ssh/config` carries an Azure DevOps entry:

```
Host ssh.dev.azure.com
    User git
    PreferredAuthentications publickey
    StrictHostKeyChecking accept-new
    ProxyCommand nc -X connect -x ${HTTPS_PROXY#*://} %h %p
```

Reaching the host and authenticating to it are separate problems.

**Reaching it.** The sandbox proxy reads the destination host from a `CONNECT` line or the
TLS SNI. Raw SSH carries neither, so the proxy sees an IP and a `ssh.dev.azure.com:22` allow
rule cannot match. `ProxyCommand` makes ssh issue `CONNECT ssh.dev.azure.com:22` first,
putting the name back on the wire. `HTTPS_PROXY` must carry no trailing slash; ssh's
`/bin/sh` does the expansion. Port 22 still has to be allowed, and a project or group mixin
owns that rule, next to the repos it serves.

**Authenticating.** The sandbox holds no private key and borrows the host's through ssh agent
forwarding — mechanics and the empty-agent failure mode in
[sbx-README](../../../sbx-README.md) §7. What that needs on this host, once:

```fish
systemctl --user enable --now ssh-agent.socket
set -gx SSH_AUTH_SOCK $XDG_RUNTIME_DIR/ssh-agent.socket   # in config.fish
ssh-add ~/.ssh/<azure-key>                                # once per boot
```

with `AddKeysToAgent yes` under the `Host ssh.dev.azure.com` block in the host's
`~/.ssh/config`, which loads that one key on first host-side use and keeps the forwarded set
narrow. A `Permission denied (password,publickey)` from Azure means the agent is empty, not
that the tunnel failed.

`publickey` stops ssh falling through to `ssh_askpass`, absent from the image, when no key
reaches it. `accept-new` skips the host-key prompt on first connect.

Static files under `files/home/` are the route here rather than `setup.files`, which writes
as the agent user and fails the whole kit apply with `ERROR: failed to apply kit to sandbox`
on any `path:` outside `/home/agent/`. The copy creates `~/.ssh` itself, and ssh accepts mode
`0644` on a config it owns.
