"""data_cleanup: clonoth_fs temp files left by a killed writer are pruned under data/ and config/."""
from __future__ import annotations

import os
import time

import engine.data_cleanup as dc


def test_stale_clonoth_fs_temp_files_pruned_in_data_and_config(tmp_path, monkeypatch):
    data, config = tmp_path / "data", tmp_path / "config"
    monkeypatch.setattr(dc, "DATA_DIR", data)
    monkeypatch.setattr(dc, "CONFIG_DIR", config)
    old = time.time() - dc.TEMP_MAX_AGE - 60
    stale = [data / "x" / ".a.json.k1.tmp", config / ".runtime.yaml.k2.tmp", config / "nodes" / ".n.yaml.k3.tmp"]
    fresh = config / ".policy.yaml.k4.tmp"
    for p in [*stale, fresh, config / "runtime.yaml"]:
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text("x", encoding="utf-8")
    for p in [*stale, config / "runtime.yaml"]:
        os.utime(p, (old, old))
    dc.purge_temp_globs()
    assert not any(p.exists() for p in stale)
    assert fresh.exists() and (config / "runtime.yaml").exists()
