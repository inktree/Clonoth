"""tools/stocktool: shipped disabled (*.disabled.py), and exposes exactly two tools once enabled."""
from __future__ import annotations

import shutil
from pathlib import Path

from toolbox.registry import _extract_tool_spec

PACK = Path(__file__).resolve().parents[1] / "tools" / "stocktool"


def _names(root: Path, *, skip_disabled: bool) -> list[str]:
    names = []
    for py in root.rglob("*.py"):
        if "__pycache__" in py.parts or py.name == "__init__.py" or py.name.startswith("_"):
            continue
        if skip_disabled and py.name.endswith(".disabled.py"):
            continue
        spec, _ = _extract_tool_spec(py)
        if spec:
            names.append(spec.get("name"))
    return sorted(names)


def test_stocktool_is_disabled_by_default():
    assert _names(PACK, skip_disabled=True) == []


def test_enabling_stocktool_exposes_exactly_two_tools(tmp_path):
    pack = tmp_path / "stocktool"
    shutil.copytree(PACK, pack, ignore=shutil.ignore_patterns("__pycache__"))
    for entry in pack.glob("*.disabled.py"):
        entry.rename(entry.with_name(entry.name.replace(".disabled.py", ".py")))
    assert _names(pack, skip_disabled=True) == ["stocktool_history", "stocktool_quote"]
