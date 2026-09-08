"""Shared logic for the ``<agent>-sbx`` launchers in this folder.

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

KITS_DIR = Path(__file__).resolve().parent.parent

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
    """Split ``sbx run`` arguments into workspace paths, flags and agent arguments.

    Agent arguments are everything from the ``--`` separator on, kept verbatim.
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
    """Name of the sandbox ``agent`` already has for ``workspace``, if there is one.

    Returns ``None`` when nothing matches and when ``sbx ls`` cannot be read at
    all, so that a broken sbx surfaces through the actual run instead of here.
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
    """Build the ``sbx`` command line that runs ``agent`` with ``args``.

    ``agent`` is the name in the AGENT column of ``sbx ls``; ``create_args`` are
    the kit references used when the sandbox does not exist yet. Re-attaching
    drops ``create_args`` and the workspace paths, which that form of
    ``sbx run`` refuses, and reports the switch on stderr.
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


def run(agent: str, create_args: list[str], args: list[str]) -> None:
    """Replace this process with the ``sbx`` command from :func:`build_command`."""
    command = build_command(agent, create_args, args)

    try:
        os.execvp(command[0], command)
    except FileNotFoundError:
        sys.exit("sbx not found in PATH")
