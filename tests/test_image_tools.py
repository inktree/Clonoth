"""Optional image tools (gemini_image / gpt_image_2): discovery and offline behavior."""
from __future__ import annotations

import json
import os
import subprocess
import sys
from pathlib import Path

import pytest

from toolbox.registry import _extract_tool_spec

ROOT = Path(__file__).resolve().parents[1]
TOOLS = ROOT / "tools"
IMAGE_TOOLS = {"gemini_image.py": "gemini_image", "gpt_image_2.py": "gpt_image_2"}


@pytest.mark.parametrize("rel, name", sorted(IMAGE_TOOLS.items()))
def test_image_tool_spec_is_discoverable(rel, name):
    spec, _ = _extract_tool_spec(TOOLS / rel)
    assert spec and spec.get("name") == name


@pytest.mark.parametrize("rel, slot", [("gemini_image.py", "image"), ("gpt_image_2.py", "image_gpt")])
def test_image_tool_without_slot_fails_naming_the_setting(tmp_path, rel, slot):
    env = {**os.environ, "PYTHONIOENCODING": "utf-8", "CLONOTH_WORKSPACE": str(tmp_path)}
    proc = subprocess.run(
        [sys.executable, str(TOOLS / rel)], input=json.dumps({"prompt": "a cat"}),
        capture_output=True, text=True, encoding="utf-8", timeout=60, env=env, cwd=str(tmp_path),
    )
    payload = json.loads(proc.stdout.strip().splitlines()[-1])
    assert proc.returncode == 1 and payload["ok"] is False
    assert "设置 → 模型 → " in payload["error"] and "生图" in payload["error"]
