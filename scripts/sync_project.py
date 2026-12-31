#!/usr/bin/env python3
"""
Project Synchronization & Type A Static Quality Gate Engine (4-Stage Pipeline).
"""
import argparse
import json
import os
import re
import sys
from typing import Dict, List, Optional, Tuple

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
if SCRIPT_DIR not in sys.path:
    sys.path.insert(0, SCRIPT_DIR)

from utils import resolve_repo_root  # noqa: E402
from version_engine import get_strategy  # noqa: E402

try:
    import yaml  # type: ignore
except ImportError:
    yaml = None

ANY_LOG_HEADER_PATTERN = re.compile(r"^\[[^\]]+\]\s+")
VERSION_LOG_HEADER_PATTERN = re.compile(
    r"^\[(\d{4}/\d{2}/\d{2})\s+"
    r"(v\d+\.\d+\.\d+(?:-[\w.\-]+)?|v\d+\.\d+\.\d{8}\.\d+(?:-[\w.\-]+)?)"
    r"\]\s+(.+)$"
)
DATE_HEADER_PATTERN = re.compile(r"^\[(\d{4}/\d{2}/\d{2})\b")
SEMVER_PATTERN = re.compile(r"^v\d+\.\d+\.\d+(?:-[\w.\-]+)?$")
CALVER_PATTERN = re.compile(r"^v\d+\.\d+\.\d{8}\.\d+(?:-[\w.\-]+)?$")
KEBAB_MD_PATTERN = re.compile(r"^[a-z0-9][a-z0-9\-]*\.md$")
UPPER_MD_PATTERN = re.compile(r"^[A-Z0-9][A-Z0-9\-]*\.md$")
EXCLUDED_DIRS = {
    ".git", ".venv", "venv", "node_modules", "logs", "refer", ".council", "__pycache__"
}


def _load_project_meta(repo_root: str) -> Tuple[Optional[dict], Optional[str]]:
    meta_path = os.path.join(repo_root, "project-meta.json")
    if not os.path.exists(meta_path):
        return None, "project-meta.json not found."
    try:
        with open(meta_path, "r", encoding="utf-8") as f:
            data = json.load(f)
        if not isinstance(data, dict):
            return None, "project-meta.json must be a JSON object."
        return data, None
    except (json.JSONDecodeError, OSError) as exc:
        return None, f"Invalid project-meta.json: {exc}"


def _save_project_meta(repo_root: str, meta: dict) -> None:
    clean_meta = {
        "name": meta.get("name", os.path.basename(os.path.abspath(repo_root))),
        "version": meta.get("version", "v0.1.0"),
        "version_strategy": meta.get("version_strategy", "semver"),
    }
    with open(os.path.join(repo_root, "project-meta.json"), "w", encoding="utf-8", newline="\n") as f:
        json.dump(clean_meta, f, indent=2, ensure_ascii=False)
        f.write("\n")


def parse_cold_history(log_path: str) -> Dict[str, object]:
    """Stage 1: Parse plan/cold-history.log latest formal entry & chronological order."""
    result: Dict[str, object] = {"exists": os.path.exists(log_path), "dates": [], "order_error": None, "latest": None}
    if not result["exists"]:
        return result
    with open(log_path, "r", encoding="utf-8") as f:
        lines = f.read().splitlines()

    dates: List[str] = []
    formal_headers: List[Tuple[int, str, str, str]] = []
    for idx, line in enumerate(lines):
        if dm := DATE_HEADER_PATTERN.match(line):
            dates.append(dm.group(1))
        if vm := VERSION_LOG_HEADER_PATTERN.match(line):
            formal_headers.append((idx, vm.group(1), vm.group(2), vm.group(3).strip()))

    result["dates"] = dates
    if len(dates) >= 2 and (dates[0] > dates[-1] or any(dates[i] > dates[i + 1] for i in range(len(dates) - 1))):
        result["order_error"] = (
            "plan/cold-history.log dates are out of chronological order "
            "(Prepend-at-Top detected; expected oldest-to-newest Append-at-Bottom)."
        )

    if formal_headers:
        start_idx, date_str, version, title = formal_headers[-1]
        todo_ref: Optional[str] = None
        commit_msg: Optional[str] = None
        summary: List[str] = []
        in_summary = False
        for line in lines[start_idx + 1:]:
            if ANY_LOG_HEADER_PATTERN.match(line):
                break
            stripped = line.strip()
            if stripped.startswith("- todo_ref:"):
                in_summary, todo_ref = False, stripped.split(":", 1)[1].strip()
            elif stripped.startswith("- commit:"):
                in_summary, commit_msg = False, stripped.split(":", 1)[1].strip()
            elif stripped.startswith("- summary:"):
                in_summary = True
            elif stripped.startswith("- ") and not line.startswith("  "):
                in_summary = False
            elif in_summary and (bm := re.match(r"^\s*\*\s+(.+)$", line)):
                summary.append(bm.group(1).strip())
        result["latest"] = {
            "date": date_str, "version": version, "title": title,
            "todo_ref": todo_ref, "commit": commit_msg, "summary": summary,
        }
    return result


def sync_process_md(repo_root: str, latest_entry: Optional[dict], target_version: str, dry_run: bool = False) -> bool:
    """Stage 2 & 4: Idempotently check todo_ref and sync version in plan/PROCESS.md."""
    process_path = os.path.join(repo_root, "plan", "PROCESS.md")
    if not os.path.exists(process_path):
        return False
    with open(process_path, "r", encoding="utf-8") as f:
        original = f.read()

    lines = original.splitlines(keepends=True)
    todo_ref = (latest_entry or {}).get("todo_ref") or ""
    valid_todo = bool(todo_ref and todo_ref.lower() not in {"null", "none", "n/a", "-"})
    matched = valid_todo and any(
        re.match(r"^\s*- \[[xX]\]\s+", ln) and todo_ref in ln
        for ln in lines
    )
    updated_lines: List[str] = []
    for line in lines:
        if re.match(r"^- \*\*目前版本\*\*：.*$", line.rstrip("\r\n")):
            ending = "\n" if line.endswith("\n") else ""
            line = f"- **目前版本**：{target_version}{ending}"
        elif valid_todo and not matched and re.match(r"^\s*- \[ \]\s+", line) and todo_ref in line:
            line = line.replace("- [ ]", "- [x]", 1)
            matched = True
        updated_lines.append(line)

    updated = "".join(updated_lines)
    if updated == original:
        return False
    if dry_run:
        print(f"[DRY-RUN] Would update {process_path}")
    else:
        with open(process_path, "w", encoding="utf-8", newline="\n") as f:
            f.write(updated)
        print(f"[SYNC] Updated {process_path}")
    return True


def sync_memory_md(repo_root: str, latest_entry: Optional[dict], dry_run: bool = False) -> bool:
    """Stage 3: Idempotently prepend latest summary to plan/MEMORY.md (cap 5)."""
    if not latest_entry:
        return False
    summary, version, title = latest_entry.get("summary") or [], latest_entry.get("version") or "", latest_entry.get("title") or ""
    memory_path = os.path.join(repo_root, "plan", "MEMORY.md")
    if not summary or not version or not os.path.exists(memory_path):
        return False
    with open(memory_path, "r", encoding="utf-8") as f:
        original = f.read()

    header_match = re.search(r"^(##\s+.*最近變更索引.*)$", original, re.MULTILINE)
    if not header_match:
        return False
    section_start = header_match.end()
    next_section = re.search(r"^##\s+", original[section_start:], re.MULTILINE)
    section_end = section_start + next_section.start() if next_section else len(original)
    section_body = original[section_start:section_end]
    if re.search(rf"^###\s+{re.escape(version)}(?:\s|$)", section_body, re.MULTILINE):
        return False

    cleaned = section_body.replace("（初始化完成，尚無變更記錄）", "").strip()
    existing = [c.strip() for c in re.split(r"(?=^### )", cleaned, flags=re.MULTILINE) if c.strip().startswith("### ")] if cleaned else []
    bullets = "\n".join(f"  * {item}" for item in summary)
    kept = [f"### {version} {title}\n- **變更項目**：\n{bullets}"] + existing[:4]
    updated = original[:section_start] + "\n\n" + "\n\n".join(kept) + "\n" + original[section_end:]
    if updated == original:
        return False
    if dry_run:
        print(f"[DRY-RUN] Would update {memory_path} with {version}")
    else:
        with open(memory_path, "w", encoding="utf-8", newline="\n") as f:
            f.write(updated)
        print(f"[SYNC] Updated {memory_path} with {version}")
    return True


def propagate_package_versions(repo_root: str, version: str, dry_run: bool = False) -> None:
    """Stage 4: Propagate version to package.json / plugin.json if present."""
    for root, dirs, files in os.walk(repo_root):
        rel_dir = os.path.relpath(root, repo_root).replace(os.sep, "/")
        dirs[:] = [d for d in dirs if d not in EXCLUDED_DIRS and not (rel_dir == "docs" and d == "migration")]
        for fname in files:
            if fname not in {"package.json", "plugin.json"}:
                continue
            fpath = os.path.join(root, fname)
            with open(fpath, "r", encoding="utf-8") as f:
                content = f.read()
            updated = re.sub(r'"version"\s*:\s*"[^"]+"', f'"version": "{version}"', content)
            if updated != content:
                if dry_run:
                    print(f"[DRY-RUN] Would update {fpath} -> {version}")
                else:
                    with open(fpath, "w", encoding="utf-8", newline="\n") as f:
                        f.write(updated)
                    print(f"[SYNC] Propagated version to {fpath} -> {version}")


def _extract_blocks_and_prose(content: str) -> Tuple[List[Tuple[str, str]], str]:
    """Separate fenced code blocks from prose while handling quotes/indents."""
    blocks: List[Tuple[str, str]] = []
    prose_lines: List[str] = []
    in_fence, fence_char, fence_len, fence_lang, fence_lines = False, "", 0, "", []
    for line in content.splitlines():
        if not in_fence:
            if m := re.match(r"^[ \t>]*(?P<fence>`{3,}|~{3,})(?P<lang>[a-zA-Z0-9_-]*)\s*$", line):
                in_fence = True
                fence_char, fence_len, fence_lang, fence_lines = m.group("fence")[0], len(m.group("fence")), m.group("lang").lower(), []
            else:
                prose_lines.append(line)
        else:
            if cm := re.match(r"^[ \t>]*(?P<fence>`{3,}|~{3,})\s*$", line):
                if cm.group("fence")[0] == fence_char and len(cm.group("fence")) >= fence_len:
                    blocks.append((fence_lang, "\n".join(fence_lines)))
                    in_fence = False
                    continue
            fence_lines.append(re.sub(r"^[ \t]*>[ \t]?", "", line))
    prose = re.sub(r"`[^`\n]+`", "", "\n".join(prose_lines))
    return blocks, prose


def _check_markdown_tree(repo_root: str, errors: List[str]) -> None:
    """Run Type A checks across active Markdown files."""
    for root, dirs, files in os.walk(repo_root):
        rel_dir = os.path.relpath(root, repo_root).replace(os.sep, "/")
        dirs[:] = [
            d for d in dirs
            if d not in EXCLUDED_DIRS and not ((rel_dir == "docs" and d == "migration") or rel_dir.startswith("docs/migration"))
        ]
        for fname in sorted(files):
            if not fname.endswith(".md"):
                continue
            fpath = os.path.join(root, fname)
            rel_path = os.path.relpath(fpath, repo_root).replace(os.sep, "/")
            if rel_path.startswith("docs/") and fname != "README.md" and not KEBAB_MD_PATTERN.match(fname):
                errors.append(f"[Type A] Non-kebab-case filename in docs/: {rel_path}")
            if os.path.dirname(rel_path) == "plan" and not UPPER_MD_PATTERN.match(fname):
                errors.append(f"[Type A] Non-UPPER-CASE filename in plan/: {rel_path}")
            with open(fpath, "r", encoding="utf-8") as f:
                blocks, prose = _extract_blocks_and_prose(f.read())

            for idx, (lang, body) in enumerate(blocks, 1):
                if "..." in body or "[待填入]" in body or not body.strip():
                    continue
                if lang == "json":
                    try:
                        json.loads(body)
                    except json.JSONDecodeError as exc:
                        errors.append(f"[Type A] Invalid JSON block #{idx} in {rel_path}: {exc}")
                elif lang in {"yaml", "yml"} and yaml is not None:
                    try:
                        yaml.safe_load(body)
                    except yaml.YAMLError as exc:
                        errors.append(f"[Type A] Invalid YAML block #{idx} in {rel_path}: {exc}")

            if re.search(r"file:///[^\s`\"')>\]]+", prose):
                errors.append(f"[Type A] Forbidden internal file:/// link in {rel_path}")

            for raw_link in re.findall(r"\[\[([^\]]+)\]\]", prose):
                target = raw_link.split("|", 1)[0].split("#", 1)[0].strip()
                if not target or any(ch in target for ch in "<>[]") or target in {"FileName", "Obsidian Wiki Link"}:
                    continue
                candidates = [os.path.join(repo_root, target), os.path.join(root, target)]
                if not target.endswith("/"):
                    candidates.extend([os.path.join(repo_root, target + ".md"), os.path.join(root, target + ".md")])
                if not any(os.path.exists(c) for c in candidates):
                    errors.append(f"[Type A] Broken Wiki Link [[{raw_link}]] in {rel_path}")


def run_static_checks(
    repo_root: str,
    meta_override: Optional[dict] = None,
    process_version_override: Optional[str] = None,
) -> Tuple[List[str], List[str]]:
    """Run all Type A static checks; return (errors, warnings)."""
    errors: List[str] = []
    warnings: List[str] = []
    meta, meta_err = (meta_override, None) if meta_override is not None else _load_project_meta(repo_root)
    if meta_err:
        errors.append(meta_err)

    strategy_name = str((meta or {}).get("version_strategy", ""))
    meta_version = str((meta or {}).get("version", ""))
    if meta is not None:
        if strategy_name not in {"semver", "calver"}:
            errors.append(f"Invalid version_strategy in project-meta.json: {strategy_name!r}")
        elif strategy_name == "semver" and not SEMVER_PATTERN.match(meta_version):
            errors.append(f"Invalid SemVer version in project-meta.json: {meta_version!r}")
        elif strategy_name == "calver" and not CALVER_PATTERN.match(meta_version):
            errors.append(f"Invalid CalVer version in project-meta.json: {meta_version!r}")

    process_path = os.path.join(repo_root, "plan", "PROCESS.md")
    if not os.path.exists(process_path):
        errors.append("plan/PROCESS.md not found.")
    elif meta is not None:
        if process_version_override is not None:
            proc_ver = process_version_override
        else:
            with open(process_path, "r", encoding="utf-8") as f:
                m = re.search(r"^- \*\*目前版本\*\*：(.+)$", f.read(), re.MULTILINE)
            proc_ver = m.group(1).strip() if m else ""
        if not proc_ver:
            errors.append("Missing '- **目前版本**：<ver>' line in plan/PROCESS.md.")
        elif proc_ver != meta_version:
            errors.append(f"Version mismatch: project-meta.json has {meta_version}, plan/PROCESS.md has {proc_ver}.")

    log_info = parse_cold_history(os.path.join(repo_root, "plan", "cold-history.log"))
    if log_info["order_error"]:
        errors.append(str(log_info["order_error"]))
    latest = log_info.get("latest")
    if isinstance(latest, dict) and meta is not None and strategy_name in {"semver", "calver"}:
        log_ver = str(latest["version"])
        if SEMVER_PATTERN.match(meta_version) or CALVER_PATTERN.match(meta_version):
            log_t = tuple(int(x) for x in log_ver.lstrip("v").split("-", 1)[0].split("."))
            meta_t = tuple(int(x) for x in meta_version.lstrip("v").split("-", 1)[0].split("."))
            if len(log_t) == len(meta_t):
                if log_t > meta_t:
                    errors.append(f"cold-history.log version {log_ver} is ahead of project-meta.json {meta_version}.")
                elif log_t < meta_t:
                    warnings.append(f"[WARNING] cold-history.log latest {log_ver} lags behind project-meta.json {meta_version}.")

    _check_markdown_tree(repo_root, errors)
    return errors, warnings


def sync_project(
    bump_type: Optional[str] = None,
    check_only: bool = False,
    dry_run: bool = False,
    repo_root: Optional[str] = None,
) -> int:
    """Execute the 4-stage sync pipeline or read-only --check gate."""
    root = repo_root or resolve_repo_root()
    if check_only:
        errors, warnings = run_static_checks(root)
        for w in warnings:
            print(w)
        for e in errors:
            print(f"[ERROR] {e}", file=sys.stderr)
        if errors:
            print(f"[CHECK] Failed with {len(errors)} error(s).", file=sys.stderr)
            return 1
        print("[CHECK] All Type A & state consistency checks passed.")
        return 0

    meta, meta_err = _load_project_meta(root)
    if meta_err or meta is None:
        print(f"[ERROR] {meta_err}", file=sys.stderr)
        return 1

    current_version = str(meta.get("version", "v0.1.0"))
    target_version = current_version
    if bump_type:
        target_version = f"v{get_strategy(root).bump(current_version.lstrip('v'), bump_type)}"
        meta["version"] = target_version
        if dry_run:
            print(f"[DRY-RUN] Would bump version: {current_version} -> {target_version}")
        else:
            _save_project_meta(root, meta)
            print(f"[SYNC] Version bumped: {current_version} -> {target_version}")

    latest = parse_cold_history(os.path.join(root, "plan", "cold-history.log")).get("latest")
    latest_entry = latest if isinstance(latest, dict) else None
    sync_process_md(root, latest_entry, target_version, dry_run=dry_run)
    sync_memory_md(root, latest_entry, dry_run=dry_run)
    propagate_package_versions(root, target_version, dry_run=dry_run)

    errors, warnings = run_static_checks(
        root,
        meta_override=meta if dry_run else None,
        process_version_override=target_version if dry_run else None,
    )
    for w in warnings:
        print(w)
    for e in errors:
        print(f"[ERROR] {e}", file=sys.stderr)
    if errors:
        print(f"[SYNC] Completed with {len(errors)} check error(s).", file=sys.stderr)
        return 1
    print("[SYNC] Synchronization and checks completed successfully.")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description="Synchronize and validate project state.")
    parser.add_argument("--bump", choices=["patch", "minor", "major"], default=None, help="Optional version bump type")
    parser.add_argument("--check", action="store_true", default=False, help="Read-only Type A & state consistency check")
    parser.add_argument("--dry-run", action="store_true", default=False, help="Preview changes without writing files")
    args = parser.parse_args()
    return sync_project(bump_type=args.bump, check_only=args.check, dry_run=args.dry_run)


if __name__ == "__main__":
    sys.exit(main())
