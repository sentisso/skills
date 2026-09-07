# Sandbox kits — our setup

Kits in this folder substitute the global agent configs that would otherwise live in `~/`
(sandboxes do not inherit host dotfiles). Every project reuses them:
`sbx run <agent> --kit <kit-dir>`. One kit per agent:

- Claude code: `claude/`

Division of documentation:
- **[../../sbx-README.md](../../sbx-README.md)** — general Docker Sandboxes documentation:
  docs snapshot plus our findings, corrections and empirically verified gotchas. Check its
  §8 before fighting any weird sandbox behavior.
- **this file** — our kit setup common to all agents: conventions, recurring workflows, hints.
- **`<kit>/README.md`** — the agent-specific setup.

## Conventions

Each kit is a **custom agent** (`kind: sandbox`), not a mixin, with this layout:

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
- **Template vs. kit split:** environment tooling (compilers, version managers, PATH fixes)
  is baked into `template/Dockerfile`; configuration and anything the agent binary manages
  itself (plugins) lives in the kit.
- **Naming:** images are `<agent>-sbx-base:vN`, referenced fully qualified in `spec.yaml`
  (`docker.io/library/…` — the store normalizes names).
- **Startup commands:** always-safe/idempotent ones first — a failing startup command aborts
  the rest (sbx-README §8).
- **Schema version:** `claude/` is on kit spec v1, which still loads through the legacy
  path. New kits are written on v2 — the loader forks on `schemaVersion` and a v2 spec
  rejects v1 field names at decode, so a kit stays wholly on one grammar. Rename map in
  sbx-README §6.

## Recurring workflows

**Run / re-attach** — pass the agent name plus `--kit` to create; re-attach by name alone:

```bash
sbx run <agent-name> --kit <kit-dir>   # create
sbx run --name <sandbox>               # re-attach
```

**Change a kit** — `--kit` applies only at sandbox creation:

```bash
sbx kit validate <kit-dir>       # authoritative; expect the known v1-auth warnings
sbx rm <sandbox> && sbx run <agent-name> --kit <kit-dir>
```

**Change a template** — rebuild and re-load, then recreate the sandbox. Loaded templates are
per-machine: repeat on every host, and after base-image updates:

```bash
docker build -t <agent>-sbx-base:vN <kit-dir>/template/
docker save <agent>-sbx-base:vN -o /tmp/t.tar
sbx template load /tmp/t.tar && rm /tmp/t.tar
```

## Hints

- Debug loop: install/startup output is not retained — `sbx rm` + `sbx run` to iterate,
  `sbx policy log` for blocked/auth-injected requests, `sbx exec <sandbox> -- <cmd>` for
  live state.
- New network hosts: plain-download hosts go in the network allow-list only, never in
  credential injection (`serviceDomains` in v1, `credentials[].apiKey.inject` in v2) —
  auth headers on a request that should not carry them corrupt downloads (sbx-README §8).
- Early Access: schema moves between releases — trust `sbx kit validate` /
  `sbx kit inspect --json` over any written docs, then update sbx-README.md and this file.
