#!/usr/bin/env python3
"""
Core Dual Versioning Strategy Engine (SemVer & CalVer)
"""
import os
import sys
import re
import json
from datetime import datetime
from typing import Tuple, List, Dict, Optional

class CalVerStrategy:
    @staticmethod
    def bump(current_version: str, bump_type: str = "patch") -> str:
        """Bump CalVer version in 1.0.YYYYMMDD.Z[-suffix] format."""
        today = datetime.now().strftime("%Y%m%d")
        ver = current_version.lstrip("v")
        match = re.match(r"^(\d+)\.(\d+)\.(\d{8})\.(\d+)(?:-(.+))?$", ver)
        if match:
            ma, mi, old_date, seq_str, suffix = match.groups()
            ma_i, mi_i, seq_i = int(ma), int(mi), int(seq_str)
            if bump_type == "major":
                res = f"{ma_i + 1}.0.{today}.1"
            elif bump_type == "minor":
                res = f"{ma_i}.{mi_i + 1}.{today}.1"
            else:
                if old_date == today:
                    res = f"{ma_i}.{mi_i}.{today}.{seq_i + 1}"
                else:
                    res = f"{ma_i}.{mi_i}.{today}.1"
            if suffix:
                res += f"-{suffix}"
            return res
        return f"1.0.{today}.1"

class SemVerStrategy:
    @staticmethod
    def bump(current_version: str, bump_type: str = "patch") -> str:
        ver = current_version.lstrip("v")
        match = re.match(r"^(\d+)\.(\d+)\.(\d+)(?:-(.+))?$", ver)
        if match:
            major, minor, patch, suffix = match.groups()
            ma, mi, pa = int(major), int(minor), int(patch)
            if bump_type == "major":
                ma += 1
                mi, pa = 0, 0
            elif bump_type == "minor":
                mi += 1
                pa = 0
            else:
                pa += 1
            res = f"{ma}.{mi}.{pa}"
            if suffix:
                res += f"-{suffix}"
            return res
        return "1.0.0-dev"

def update_repo_versions(repo_path: str, new_version: str):
    """
    Perform a single os.walk pass to update version strings across sync files.
    """
    target_files = {"project-meta.json", "package.json", "plugin.json"}
    skip_dirs = {".git", ".venv", "venv", "node_modules", "__pycache__"}
    for root, dirs, files in os.walk(repo_path):
        dirs[:] = [d for d in dirs if d not in skip_dirs]
        for f in files:
            if f in target_files:
                fpath = os.path.join(root, f)
                try:
                    with open(fpath, "r", encoding="utf-8") as file:
                        c = file.read()
                    c_updated = re.sub(r'"version"\s*:\s*"[^"]+"', f'"version": "{new_version}"', c)
                    if c_updated != c:
                        with open(fpath, "w", encoding="utf-8", newline="\n") as file:
                            file.write(c_updated)
                        print(f"[VERSION Engine] Updated {fpath} -> {new_version}")
                except Exception as e:
                    print(f"[ERROR] Updating {fpath}: {e}")

def get_strategy(repo_root: str):
    """Read project-meta.json (with .sync-state.json fallback) and return the version strategy."""
    meta_file = os.path.join(repo_root, "project-meta.json")
    legacy_file = os.path.join(repo_root, ".sync-state.json")
    target_file = None
    if os.path.exists(meta_file):
        target_file = meta_file
    elif os.path.exists(legacy_file):
        print(
            "[DEPRECATION] Using legacy .sync-state.json; please migrate to project-meta.json.",
            file=sys.stderr,
        )
        target_file = legacy_file
    if target_file:
        with open(target_file, "r", encoding="utf-8") as f:
            state = json.load(f)
        if state.get("version_strategy") == "calver":
            return CalVerStrategy()
    return SemVerStrategy()

if __name__ == "__main__":
    print("[VERSION Engine] Engine initialized.")
