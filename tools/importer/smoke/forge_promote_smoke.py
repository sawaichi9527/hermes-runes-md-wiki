#!/usr/bin/env python3
"""Self-contained smoke test for ``forge.py promote`` (stdlib only).

Builds throwaway fixture repos under a tmpdir; never touches the real wiki.

Run:
    python3 tools/importer/smoke/forge_promote_smoke.py

Each case prints PASS/FAIL; exit code is non-zero if any case fails.
Dummy tokens are fixture-local (R-20261206-<4hex>); real tokens never
appear in this file.
"""
from __future__ import annotations

import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path


IMPORTER_DIR = Path(__file__).resolve().parents[1]
FORGE = IMPORTER_DIR / "forge.py"

DRAFT_BODY = "Body of alpha proposal line one.\n\nBody line two.\n"


def make_repo(root: Path, *, status: str = "approved") -> Path:
    """Create a minimal fixture repo; return the draft path (relative)."""
    inbox = root / "wiki" / "freelancer" / "forge-inbox"
    inbox.mkdir(parents=True)

    system_dir = root / "wiki" / "_system"
    system_dir.mkdir(parents=True)
    (system_dir / "change-history.md").write_text(
        "# Hermes Runes Change History\n\n", encoding="utf-8"
    )

    draft_rel = "wiki/freelancer/forge-inbox/proposal-alpha.md"
    (root / draft_rel).write_text(
        "---\n"
        "title: Alpha Section\n"
        "project: freelancer\n"
        f"status: {status}\n"
        "operation_id: forge-20261206-000000-alpha001\n"
        "---\n"
        "\n"
        "# Alpha Section\n"
        "\n"
        f"{DRAFT_BODY}",
        encoding="utf-8",
    )
    return Path(draft_rel)


def promote(
    root: Path,
    draft_rel: str,
    target_rel: str,
    token: str,
    *,
    json_out: bool = False,
) -> subprocess.CompletedProcess:
    cmd = [
        sys.executable,
        str(FORGE),
        "promote",
        "--path",
        draft_rel,
        "--to",
        target_rel,
        "--token",
        token,
        "--root",
        str(root),
    ]
    if json_out:
        cmd.append("--json")
    return subprocess.run(cmd, capture_output=True, text=True)


def read_draft(root: Path) -> str:
    return (root / "wiki" / "freelancer" / "forge-inbox" / "proposal-alpha.md").read_text(
        encoding="utf-8"
    )


def front_matter(text: str) -> str:
    lines = text.split("\n")
    assert lines[0].strip() == "---"
    for idx in range(1, len(lines)):
        if lines[idx].strip() == "---":
            return "\n".join(lines[1:idx])
    raise AssertionError("frontmatter not terminated")


def latest_manifest(root: Path) -> dict:
    ops = sorted((root / "var" / "operations").glob("*.json"))
    assert ops, "no operation manifests written"
    return json.loads(ops[-1].read_text(encoding="utf-8"))


# ---------------------------------------------------------------- cases


def case_a(tmp: Path) -> list[str]:
    """Happy path: approved draft + valid token -> exit 0 + all artifacts."""
    root = tmp / "a"
    root.mkdir()
    draft_rel = str(make_repo(root))
    target_rel = "wiki/freelancer/target-alpha.md"
    token = "R-20261206-abcd"

    proc = promote(root, draft_rel, target_rel, token, json_out=True)
    errors: list[str] = []

    if proc.returncode != 0:
        errors.append(f"exit={proc.returncode} stderr={proc.stderr.strip()}")
        return errors

    # JSON output contract
    try:
        payload = json.loads(proc.stdout)
    except json.JSONDecodeError:
        errors.append(f"stdout not JSON: {proc.stdout!r}")
        payload = {}
    for key in ("status", "operation", "operation_id", "source_path", "target_path", "manifest_path"):
        if key not in payload:
            errors.append(f"json result missing key: {key}")
    if payload.get("status") != "PASS":
        errors.append(f"status != PASS: {payload.get('status')}")
    if payload.get("operation") != "forge.promote":
        errors.append(f"operation != forge.promote: {payload.get('operation')}")

    # Target file created with heading + body
    target_path = root / target_rel
    if not target_path.exists():
        errors.append(f"target not created: {target_rel}")
    else:
        target_text = target_path.read_text(encoding="utf-8")
        if "## Alpha Section" not in target_text:
            errors.append("target missing '## Alpha Section'")
        if "Body of alpha proposal line one." not in target_text:
            errors.append("target missing body content")

    # Draft frontmatter markers
    fm = front_matter(read_draft(root))
    if "promoted: true" not in fm:
        errors.append("draft frontmatter missing 'promoted: true'")
    if "promoted_at: " not in fm:
        errors.append("draft frontmatter missing 'promoted_at:'")
    if f"promoted_to: {target_rel}" not in fm:
        errors.append(f"draft frontmatter missing 'promoted_to: {target_rel}'")

    # change-history entry; token must NOT appear in wiki files
    ch = (root / "wiki" / "_system" / "change-history.md").read_text(encoding="utf-8")
    if "TYPE: PROMOTE" not in ch:
        errors.append("change-history missing TYPE: PROMOTE")
    if target_rel not in ch:
        errors.append("change-history missing target path")
    if "forge-20261206-000000-alpha001" not in ch:
        errors.append("change-history missing proposal operation_id")
    if token in ch:
        errors.append("token leaked into change-history")

    # Operation manifest
    try:
        manifest = latest_manifest(root)
    except AssertionError as exc:
        errors.append(str(exc))
        return errors
    if manifest.get("operation") != "forge.promote":
        errors.append(f"manifest operation != forge.promote: {manifest.get('operation')}")
    if manifest.get("write") is not True:
        errors.append("manifest write != true")
    extra = manifest.get("extra") or {}
    if extra.get("token_id") != token:
        errors.append("manifest extra.token_id mismatch")
    if extra.get("title") != "Alpha Section":
        errors.append("manifest extra.title mismatch")
    if extra.get("source_path") != draft_rel:
        errors.append("manifest extra.source_path mismatch")
    if extra.get("proposal_id") != "forge-20261206-000000-alpha001":
        errors.append("manifest extra.proposal_id mismatch")

    return errors


def case_b(tmp: Path) -> list[str]:
    """Single-use token: same token twice -> non-zero + 'already used'."""
    root = tmp / "b"
    root.mkdir()
    draft_rel = str(make_repo(root))
    token = "R-20261206-1234"

    first = promote(root, draft_rel, "wiki/freelancer/t1.md", token)
    errors: list[str] = []
    if first.returncode != 0:
        errors.append(f"first promote failed: {first.stderr.strip()}")
        return errors

    second = promote(root, draft_rel, "wiki/freelancer/t2.md", token)
    if second.returncode == 0:
        errors.append("second promote with same token exited 0")
    if "already used" not in second.stderr:
        errors.append(f"stderr missing 'already used': {second.stderr.strip()}")

    return errors


def case_c(tmp: Path) -> list[str]:
    """Unapproved source: status: draft -> non-zero exit."""
    root = tmp / "c"
    root.mkdir()
    draft_rel = str(make_repo(root, status="draft"))
    token = "R-20261206-ef01"

    proc = promote(root, draft_rel, "wiki/freelancer/t1.md", token)
    errors: list[str] = []
    if proc.returncode == 0:
        errors.append("promote of draft-status source exited 0")
    if "not approved" not in proc.stderr:
        errors.append(f"stderr unexpected: {proc.stderr.strip()}")
    if (root / "wiki" / "freelancer" / "t1.md").exists():
        errors.append("target created despite unapproved source")

    return errors


def case_d(tmp: Path) -> list[str]:
    """Bad token format (R-2026-XYZ) -> non-zero exit."""
    root = tmp / "d"
    root.mkdir()
    draft_rel = str(make_repo(root))

    proc = promote(root, draft_rel, "wiki/freelancer/t1.md", "R-2026-XYZ")
    errors: list[str] = []
    if proc.returncode == 0:
        errors.append("bad token exited 0")
    if "invalid token" not in proc.stderr:
        errors.append(f"stderr unexpected: {proc.stderr.strip()}")

    return errors


def case_e(tmp: Path) -> list[str]:
    """Idempotency: same draft+target twice (distinct tokens) -> 2nd exit 2."""
    root = tmp / "e"
    root.mkdir()
    draft_rel = str(make_repo(root))
    target_rel = "wiki/freelancer/t1.md"

    first = promote(root, draft_rel, target_rel, "R-20261206-2222")
    errors: list[str] = []
    if first.returncode != 0:
        errors.append(f"first promote failed: {first.stderr.strip()}")
        return errors

    second = promote(root, draft_rel, target_rel, "R-20261206-3333")
    if second.returncode != 2:
        errors.append(f"second promote exit={second.returncode} (want 2)")
    if "section already present" not in second.stderr:
        errors.append(f"stderr missing 'section already present': {second.stderr.strip()}")

    # Target must contain exactly one section heading
    target_text = (root / target_rel).read_text(encoding="utf-8")
    if target_text.count("## Alpha Section") != 1:
        errors.append("target has duplicate section headings")

    # promoted_to must still be the scalar (single target)
    fm = front_matter(read_draft(root))
    if f"promoted_to: {target_rel}" not in fm:
        errors.append("promoted_to scalar changed on rejected re-promote")

    return errors


def case_f(tmp: Path) -> list[str]:
    """Multi-target: same draft, two targets -> promoted_to becomes flow list."""
    root = tmp / "f"
    root.mkdir()
    draft_rel = str(make_repo(root))
    t1 = "wiki/freelancer/t1.md"
    t2 = "wiki/freelancer/sub/deep/t2.md"

    first = promote(root, draft_rel, t1, "R-20261206-4444")
    second = promote(root, draft_rel, t2, "R-20261206-5555")
    errors: list[str] = []

    if first.returncode != 0:
        errors.append(f"first promote failed: {first.stderr.strip()}")
    if second.returncode != 0:
        errors.append(f"second promote failed: {second.stderr.strip()}")
    if errors:
        return errors

    if not (root / t1).exists() or not (root / t2).exists():
        errors.append("one of the targets missing")

    fm = front_matter(read_draft(root))
    promoted_to_lines = [l for l in fm.split("\n") if l.strip().startswith("promoted_to:")]
    if len(promoted_to_lines) != 1:
        errors.append(f"expected one promoted_to line, got {len(promoted_to_lines)}")
        return errors
    value = promoted_to_lines[0].split(":", 1)[1].strip()
    if not (value.startswith("[") and value.endswith("]")):
        errors.append(f"promoted_to is not a flow list: {value}")
        return errors
    items = [item.strip() for item in value[1:-1].split(",")]
    if t1 not in items or t2 not in items:
        errors.append(f"flow list missing targets: {items}")
    if len(items) != len(set(items)):
        errors.append(f"flow list has duplicates: {items}")

    return errors


CASES = [
    ("A happy path", case_a),
    ("B single-use token", case_b),
    ("C unapproved source", case_c),
    ("D bad token format", case_d),
    ("E idempotency guard", case_e),
    ("F multi-target flow list", case_f),
]


def main() -> int:
    if not FORGE.exists():
        print(f"FAIL forge.py not found: {FORGE}")
        return 1

    tmp_root = Path(tempfile.mkdtemp(prefix="forge_promote_smoke_"))
    failures = 0

    try:
        for name, fn in CASES:
            try:
                errors = fn(tmp_root)
            except Exception as exc:  # noqa: BLE001 - report, don't crash
                errors = [f"exception: {exc}"]

            if errors:
                failures += 1
                print(f"[{name}] FAIL")
                for err in errors:
                    print(f"    - {err}")
            else:
                print(f"[{name}] PASS")
    finally:
        shutil.rmtree(tmp_root, ignore_errors=True)

    total = len(CASES)
    print(f"\n{total - failures}/{total} cases passed")
    return 1 if failures else 0


if __name__ == "__main__":
    raise SystemExit(main())