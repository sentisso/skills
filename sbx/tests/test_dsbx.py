#!/usr/bin/env python3
"""Self-check for bin/dsbx: run `./test_dsbx.py`, a traceback means failure."""

import sys
from importlib.machinery import SourceFileLoader
from importlib.util import module_from_spec, spec_from_loader
from pathlib import Path

sys.dont_write_bytecode = True

# bin/dsbx has no .py suffix, so it needs an explicit loader.
loader = SourceFileLoader("dsbx", str(Path(__file__).resolve().parent / "bin" / "dsbx"))
dsbx = module_from_spec(spec_from_loader("dsbx", loader))
loader.exec_module(dsbx)


def test_env_agent():
    assert dsbx.env_agent('schemaVersion: "1"\nagent: pi\nkits: []\n') == "pi"
    assert dsbx.env_agent("agent: 'claude'  # built-in\n") == "claude"

    # an indented agent: belongs to some other block
    assert dsbx.env_agent("env:\n    agent: x\n") is None


def test_parse_args():
    cwd = Path("/work")

    assert dsbx.parse_args([], cwd) == (cwd, [])
    assert dsbx.parse_args(["app"], cwd) == (Path("/work/app"), [])
    assert dsbx.parse_args(["../x"], cwd) == (Path("/x"), [])

    # everything after -- goes to `sbx env run` untouched
    assert dsbx.parse_args(["/abs", "--", "-d"], cwd) == (Path("/abs"), ["-d"])
    assert dsbx.parse_args(["--", "--env-arg", "k=v"], cwd) == (
        cwd,
        ["--env-arg", "k=v"],
    )


def test_overlay_text():
    assert (
        dsbx.overlay_text(Path("/w/a b")) == 'env:\n    AGENT_WORKING_DIR: "/w/a b"\n'
    )


if __name__ == "__main__":
    for name, test in sorted(globals().items()):
        if name.startswith("test_"):
            test()
