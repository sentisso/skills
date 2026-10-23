"""Shared logic for the ``<agent>-sbx`` launchers in ``bin/``.

A kit applies only when a sandbox is created: ``sbx run`` refuses a kit (and any
workspace argument) once the workspace has a sandbox, and wants
``sbx run --name <sandbox>`` instead. :func:`run` picks the right form, so a
launcher can just describe how its agent is created.
"""

import json
import os
import subprocess
import sys
from pathlib import Path

KITS_DIR = Path(__file__).resolve().parent

# `sbx run` flags that take their value as the next argument, so the value is not
# mistaken for a workspace path. The `--flag=value` form needs no entry.
VALUE_FLAGS = {
    "--allow-network",
    "--cloud-api-url",
    "--cpus",
    "--deny-network",
    "--detach-keys",
    "-e",
    "--env",
    "--env-file",
    "--image-ref",
    "--kit",
    "--kit-arg",
    "--kit-args-file",
    "-m",
    "--memory",
    "--name",
    "--on-timeout",
    "--platform",
    "--profile",
    "-p",
    "--publish",
    "--static-mcp",
    "-t",
    "--template",
    "--ttl",
    "-v",
    "--volume",
}

# Flags that leave the choice of sandbox to the caller (or to the cloud, which
# does its own reuse handling), switching the lookup below off.
SANDBOX_FLAGS = {"--name", "--new", "--cloud"}


def split_args(args: list[str]) -> tuple[list[str], list[str], list[str]]:
    """Split ``sbx run`` arguments into the groups a re-attach treats differently.

    :param args: arguments meant for ``sbx run``, as the launcher received them.
    :returns: ``(workspaces, flags, agent_args)``, where ``flags`` keeps each
        flag together with its value and ``agent_args`` is everything from the
        ``--`` separator on, verbatim.
    """
    workspaces: list[str] = []
    flags: list[str] = []
    expect_value = False

    for i, arg in enumerate(args):
        if arg == "--":
            return workspaces, flags, args[i:]

        if expect_value:
            flags.append(arg)
            expect_value = False
        elif arg.startswith("-"):
            flags.append(arg)
            expect_value = arg in VALUE_FLAGS
        else:
            workspaces.append(arg)

    return workspaces, flags, []


def existing_sandbox(agent: str, workspace: Path) -> str | None:
    """Look up the sandbox an agent already has for a workspace.

    :param agent: agent name as ``sbx ls`` reports it in its AGENT column
        (``pi``, ``claude-sbx``) — not the kit directory.
    :param workspace: absolute path, compared against the sandbox's primary
        workspace.
    :returns: the sandbox name, or ``None`` both when there is no such sandbox
        and when ``sbx ls`` cannot be read at all, so that a broken sbx surfaces
        through the actual run instead of here.
    """
    try:
        listing = subprocess.run(
            ["sbx", "ls", "--json"], capture_output=True, text=True, check=True
        )
        sandboxes = json.loads(listing.stdout).get("sandboxes") or []
    except (OSError, subprocess.CalledProcessError, ValueError, AttributeError):
        return None

    for sandbox in sandboxes:
        workspaces = sandbox.get("workspaces") or [None]

        if sandbox.get("agent") == agent and workspaces[0] == str(workspace):
            return sandbox["name"]

    return None


def build_command(agent: str, create_args: list[str], args: list[str]) -> list[str]:
    """Build the ``sbx`` command line that runs an agent, creating or re-attaching.

    Re-attaching prints a note on stderr, since it silently ignores arguments
    that only a creation accepts.

    :param agent: agent name as in the AGENT column of ``sbx ls``.
    :param create_args: arguments that select the kit when the sandbox has to be
        created: the kit reference, plus ``--kit <mixin>`` for a mixin.
    :param args: arguments the launcher received.
    :returns: the full ``sbx`` argv. A creation keeps ``args`` verbatim; a
        re-attach replaces ``create_args`` and the workspace paths with
        ``--name <sandbox>``, because ``sbx run`` rejects both once the sandbox
        exists.
    """
    workspaces, flags, agent_args = split_args(args)
    workspace = (
        Path(workspaces[0].removesuffix(":ro")).resolve() if workspaces else Path.cwd()
    )

    name = None
    if not any(flag.split("=", 1)[0] in SANDBOX_FLAGS for flag in flags):
        name = existing_sandbox(agent, workspace)

    if name is None:
        return ["sbx", "run", *create_args, *args]

    print(
        f"re-attaching to existing sandbox {name!r}; kit and workspace arguments ignored",
        file=sys.stderr,
    )

    return ["sbx", "run", "--name", name, *flags, *agent_args]


def run(agent: str, create_args: list[str], args: list[str], herdr_agent: str) -> None:
    """Replace this process with the ``sbx`` command for an agent.

    The launcher entry point: it does not return.

    :param agent: agent name as in the AGENT column of ``sbx ls``.
    :param create_args: kit arguments for a creation, see :func:`build_command`.
    :param args: arguments the launcher received, normally ``sys.argv[1:]``.
    :param herdr_agent: Herdr screen manifest for the agent, exported as
        ``HERDR_AGENT`` on the host ``sbx`` process unless already set. Herdr
        cannot see a value set inside the sandbox.
    :raises SystemExit: if ``sbx`` is not on ``PATH``.
    """
    command = build_command(agent, create_args, args)
    os.environ.setdefault("HERDR_AGENT", herdr_agent)

    try:
        os.execvp(command[0], command)
    except FileNotFoundError:
        sys.exit("sbx not found in PATH")
