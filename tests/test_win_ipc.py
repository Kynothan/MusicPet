"""Unit tests for Win32 IPC CLI parsing and fast-path stdlib-only invariant."""

from __future__ import annotations

import ast
import sys
from pathlib import Path

import pytest

from src.win_ipc import VALID_IPC_ACTIONS, parse_cli_action

WIN_IPC_PATH = Path(__file__).resolve().parent.parent / "src" / "win_ipc.py"


@pytest.mark.parametrize(
    ("argv", "expected"),
    [
        (["main.py"], None),
        (["main.py", "--action", "show_stage"], "show_stage"),
        (["main.py", "--action=open_settings"], "open_settings"),
        (["main.py", "--action", "TOGGLE_BUREAU"], "toggle_bureau"),
        (["main.py", "--foo", "bar", "--action=toggle_obs"], "toggle_obs"),
        (["main.py", "--action", "unknown_cmd"], None),
        (["main.py", "--action"], None),
    ],
)
def test_parse_cli_action(argv: list[str], expected: str | None) -> None:
    assert parse_cli_action(argv) == expected


def test_all_valid_ipc_actions_parse() -> None:
    for action in VALID_IPC_ACTIONS:
        assert parse_cli_action(["MusicPet.exe", "--action", action]) == action


def test_win_ipc_remains_100_percent_stdlib() -> None:
    """Guardrail: src/win_ipc.py runs before heavy imports and must never import third-party packages."""
    tree = ast.parse(WIN_IPC_PATH.read_text(encoding="utf-8"))
    imported: set[str] = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for alias in node.names:
                imported.add(alias.name.split(".")[0])
        elif isinstance(node, ast.ImportFrom) and node.module:
            imported.add(node.module.split(".")[0])

    non_stdlib = imported - sys.stdlib_module_names
    assert not non_stdlib, f"src/win_ipc.py must remain stdlib-only, found: {sorted(non_stdlib)}"
