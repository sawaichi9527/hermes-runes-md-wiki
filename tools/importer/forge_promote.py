#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
import re
import sys
import time
from pathlib import Path

from operation_manifest import build_manifest, write_manifest
from write_guard import (
    WriteGuardError,
    assert_promote_write_allowed,
    file_lock,
    new_operation_id,
)


# One-time symbolic token: R-<YYYYMMDD>-<4 hex>. Case-insensitive hex so
# secretary-issued tokens of either case are accepted; the date part is strict.
TOKEN_PATTERN=re.compile(r"^R-\d{8}-[0-9a-f]{4}$", re.IGNORECASE)

CHANGE_HISTORY_REL = "wiki/_system/change-history.md"


def fail(message: str) -> "SystemExit":
    print(f"ERROR: {message}", file=sys.stderr)
    return SystemExit(2)


def split_front_matter(content: str) -> tuple[list[str], int]:
    """Return (frontmatter lines, closing '---' line index)."""
    lines = content.split("\n")

    if not lines or lines[0].strip() != "---":
        raise fail("source missing frontmatter")

    for idx in range(1, len(lines)):
        if lines[idx].strip() == "---":
            return lines[1:idx], idx

    raise fail("source frontmatter not terminated")


def fm_get(fm_lines: list[str], key: str) -> str | None:
    pattern = re.compile(rf"^\s*{re.escape(key)}:\s*(.*?)\s*$", re.IGNORECASE)

    for line in fm_lines:
        match = pattern.match(line)
        if match:
            return match.group(1)

    return None


def token_already_used(root: Path, token: str) -> bool:
    ops_dir = root / "var" / "operations"

    if not ops_dir.is_dir():
        return False

    for path in sorted(ops_dir.glob("*.json")):
        try:
            data = json.loads(path.read_text(encoding="utf-8"))
        except (json.JSONDecodeError, OSError):
            continue

        extra = data.get("extra") or {}
        if extra.get("token_id") == token:
            return True

    return False


def update_front_matter(content: str, today: str, target_rel: str) -> str:
    """Insert/update promoted, promoted_at, promoted_to before the closing '---'."""
    lines = content.split("\n")
    fm_lines, close_idx = split_front_matter(content)

    def set_scalar(key: str, value: str) -> None:
        pattern = re.compile(rf"^\s*{re.escape(key)}:\s", re.IGNORECASE)

        for idx, line in enumerate(fm_lines):
            if pattern.match(line):
                fm_lines[idx] = f"{key}: {value}"
                return

        fm_lines.append(f"{key}: {value}")

    set_scalar("promoted", "true")
    set_scalar("promoted_at", today)

    # Merge promoted_to: scalar -> flow list when a second target appears.
    existing = fm_get(fm_lines, "promoted_to") or ""
    targets: list[str] = []

    if existing:
        if existing.startswith("[") and existing.endswith("]"):
            inner = existing[1:-1].strip()
            if inner:
                targets = [item.strip() for item in inner.split(",") if item.strip()]
        else:
            targets = [existing]

    if target_rel not in targets:
        targets.append(target_rel)

    if len(targets) == 1:
        value = targets[0]
    else:
        value = "[" + ", ".join(targets) + "]"

    set_scalar("promoted_to", value)

    return "\n".join(lines[:1] + fm_lines + lines[close_idx:])


def append_change_history(
    root: Path,
    target_rel: str,
    proposal_id: str,
    title: str,
    op_id: str,
) -> None:
    ch_path = root / CHANGE_HISTORY_REL
    ts = time.strftime("%Y-%m-%d %H:%M %z")

    entry = (
        f"[{ts}]\n"
        f"TYPE: PROMOTE\n"
        f"PATH: {target_rel}\n"
        f"DETAILS: Promote approved forge proposal {proposal_id} ({title}) into "
        f"{target_rel}. Governed promote via forge.py promote "
        f"(operation manifest {op_id}); user-approved.\n"
    )

    if ch_path.exists():
        text = ch_path.read_text(encoding="utf-8")
        if text and not text.endswith("\n"):
            text += "\n"
        text += "\n" + entry
    else:
        ch_path.parent.mkdir(parents=True, exist_ok=True)
        text = "# Hermes Runes Change History\n\n" + entry

    ch_path.write_text(text, encoding="utf-8")


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Promote an approved forge-inbox proposal into wiki body",
    )
    parser.add_argument("--path", required=True, help="inbox draft path (root-relative)")
    parser.add_argument("--to", required=True, help="target body path (root-relative)")
    parser.add_argument("--token", required=True, help="one-time token R-<YYYYMMDD>-<4hex>")
    parser.add_argument("--root", default=str(Path.cwd()))
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args()

    if not TOKEN_PATTERN.fullmatch(args.token):
        raise fail("invalid token format: expected R-<YYYYMMDD>-<4hex>")

    root = Path(args.root).resolve()
    source = (root / args.path).resolve()
    target = (root / args.to).resolve()

    # Single-use token enforcement (scans var/operations/*.json extra.token_id).
    if token_already_used(root, args.token):
        raise fail("token already used")

    # Source validation: must live under <root>/wiki/<project>/forge-inbox/.
    try:
        source_rel_obj = source.relative_to(root / "wiki")
    except ValueError:
        raise fail(f"source not under wiki/: {args.path}")

    if len(source_rel_obj.parts) < 3 or source_rel_obj.parts[-2] != "forge-inbox":
        raise fail(f"source not under wiki/<project>/forge-inbox/: {args.path}")

    if not source.is_file():
        raise fail(f"source not found: {args.path}")

    project = source_rel_obj.parts[0]
    source_rel = str(source.relative_to(root))

    content = source.read_text(encoding="utf-8")
    fm_lines, _close_idx = split_front_matter(content)

    status = (fm_get(fm_lines, "status") or "").strip()
    if status.lower() != "approved":
        raise fail(f"source status is not approved (found: {status or '<missing>'})")

    title = (fm_get(fm_lines, "title") or "").strip()
    if not title:
        raise fail("source frontmatter missing title")

    proposal_id = (fm_get(fm_lines, "operation_id") or "").strip() or source.stem

    body = "\n".join(content.split("\n")[_close_idx + 1:]).strip("\n")
    if not body:
        raise fail("source body is empty after frontmatter")

    # Target must be under the same project: wiki/<project>/...
    try:
        target_rel_obj = target.relative_to(root)
    except ValueError:
        raise fail(f"target escapes root: {args.to}")

    target_parts = target_rel_obj.parts
    if len(target_parts) < 2 or target_parts[0] != "wiki" or target_parts[1] != project:
        raise fail(f"target must be under wiki/{project}/: {args.to}")

    target_rel = str(target.relative_to(root))

    # Write-guard: target + draft marking + change-history are all governed writes.
    try:
        assert_promote_write_allowed(root, target, project)
        assert_promote_write_allowed(root, source, project)
        assert_promote_write_allowed(root, root / CHANGE_HISTORY_REL, project)
    except WriteGuardError as exc:
        raise fail(str(exc))

    op_id = new_operation_id("forge-promote")
    today = time.strftime("%Y-%m-%d")
    lock_path = root / "var" / "locks" / "forge.lock"

    with file_lock(lock_path):
        heading = f"## {title}"

        # Idempotency guard: refuse if the section is already present.
        if target.exists():
            existing_text = target.read_text(encoding="utf-8")
            if any(line.strip() == heading for line in existing_text.splitlines()):
                raise fail(f"section already present in target: {target_rel}")

        section = f"{heading}\n\n{body}\n"

        if target.exists():
            with target.open("a", encoding="utf-8") as handle:
                handle.write("\n" + section)
        else:
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text(section, encoding="utf-8")

        source.write_text(
            update_front_matter(content, today, target_rel),
            encoding="utf-8",
        )

        append_change_history(root, target_rel, proposal_id, title, op_id)

        manifest = build_manifest(
            operation_id=op_id,
            operation="forge.promote",
            project=project,
            write=True,
            target_path=target_rel,
            status="PASS",
            extra={
                "source_path": source_rel,
                "proposal_id": proposal_id,
                "title": title,
                "token_id": args.token,
            },
        )

        manifest_path = write_manifest(root, manifest)

    result = {
        "status": "PASS",
        "operation": "forge.promote",
        "operation_id": op_id,
        "source_path": source_rel,
        "target_path": target_rel,
        "manifest_path": str(manifest_path.relative_to(root)),
    }

    if args.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        print(f"PASS promoted {source_rel} -> {target_rel}")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())