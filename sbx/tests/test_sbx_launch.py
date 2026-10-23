#!/usr/bin/env python3
"""Self-check for sbx_launch: run `./test_sbx_launch.py`, a traceback means failure."""

import sys
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))

import sbx_launch

CREATE = ["kit-ref", "--kit", "mixin"]
SANDBOXES = {("pi", str(Path.cwd())): "pi-cwd", ("pi", "/work/other"): "pi-other"}


def build(*args, agent="pi", sandboxes=SANDBOXES):
    sbx_launch.existing_sandbox = lambda agent, workspace: sandboxes.get(
        (agent, str(workspace))
    )

    return sbx_launch.build_command(agent, CREATE, list(args))


def test_split_args():
    assert sbx_launch.split_args([]) == ([], [], [])
    assert sbx_launch.split_args([".", "/docs:ro"]) == ([".", "/docs:ro"], [], [])
    assert sbx_launch.split_args(["--clone", "."]) == (["."], ["--clone"], [])

    # a value that looks like a workspace stays with its flag
    assert sbx_launch.split_args(["--cpus", "4"]) == ([], ["--cpus", "4"], [])
    assert sbx_launch.split_args(["--env-file", "./env"]) == (
        [],
        ["--env-file", "./env"],
        [],
    )

    # everything after -- belongs to the agent, flags included
    assert sbx_launch.split_args(["--", "--new", "x"]) == ([], [], ["--", "--new", "x"])


def test_creates_without_a_sandbox():
    assert build(sandboxes={}) == ["sbx", "run", *CREATE]
    assert build("/work/other", sandboxes={}) == ["sbx", "run", *CREATE, "/work/other"]

    # the sandbox of another agent on the same workspace is not ours
    assert build(agent="claude-sbx") == ["sbx", "run", *CREATE]


def test_reattaches_to_an_existing_sandbox():
    assert build() == ["sbx", "run", "--name", "pi-cwd"]
    assert build("--", "fix it") == ["sbx", "run", "--name", "pi-cwd", "--", "fix it"]
    assert build("--cpus", "4") == ["sbx", "run", "--name", "pi-cwd", "--cpus", "4"]

    # the workspace argument picks the sandbox, then drops out
    assert build(".", "/docs:ro") == ["sbx", "run", "--name", "pi-cwd"]
    assert build("/work/other") == ["sbx", "run", "--name", "pi-other"]


def test_explicit_sandbox_choice_skips_the_lookup():
    assert build("--name", "fresh") == ["sbx", "run", *CREATE, "--name", "fresh"]
    assert build("--name=fresh") == ["sbx", "run", *CREATE, "--name=fresh"]
    assert build("--new") == ["sbx", "run", *CREATE, "--new"]


if __name__ == "__main__":
    for name, test in sorted(globals().items()):
        if name.startswith("test_"):
            test()
