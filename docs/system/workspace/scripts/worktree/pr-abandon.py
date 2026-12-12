#!/usr/bin/env python3
"""raw-20261211T141643Z: abandoned-review closeout command.

Given a raw issue whose review concluded "abandon" (L0 direction rejected),
this command performs the full fork exit — never a silent force discard:

  1. close the platform PR(s) via the adapter (role-aware, gitee/github),
  2. archive the *unmerged* tip to refs/archive/raw-<key>/<ts> (recoverable),
  3. mark the raw / I-* docs `dropped` with a closeout_note carrying the
     human reason + archived ref,
  4. only then delete the local branch.

Safety invariants:
  - `--reason` is mandatory (the human judgment is recorded, not invented).
  - `--dry-run` prints the plan and touches nothing.
  - if any platform close or the archive fails, the branch is NOT deleted
    (fail-closed: no unrecoverable loss).
  - only `pass` authorizes merge (review_verdict.is_passing); `dropped` from
    this command is a non-blocking fork, never a merge authorization.
"""
from __future__ import annotations

import argparse
import datetime as _dt
import json
import subprocess
import sys
from pathlib import Path

SCRIPT_DIR = Path(__file__).resolve().parent
SCRIPTS = SCRIPT_DIR.parent
REPO = SCRIPTS.parent.parent.parent  # docs/system/workspace/scripts/... -> repo root
ADAPTER = SCRIPTS / "sync" / "platform-adapter.py"


def _git(project: Path, *args: str) -> subprocess.CompletedProcess:
    return subprocess.run(["git", "-C", str(project), *args],
                          text=True, capture_output=True)


def find_prs(raw_key: str, project: Path) -> list[dict]:
    """Find platform PRs for a raw key via the adapter (read-only)."""
    r = subprocess.run(
        [sys.executable, str(ADAPTER), "find-prs-by-raw", raw_key],
        text=True, capture_output=True, cwd=str(project),
    )
    if r.returncode != 0:
        return []
    try:
        data = json.loads(r.stdout)
    except Exception:
        return []
    return [m for m in (data.get("matches") or []) if m.get("number")]


def close_pr(platform: str, number: str, project: Path) -> dict:
    r = subprocess.run(
        [sys.executable, str(ADAPTER), "close-pr", platform, str(number)],
        text=True, capture_output=True, cwd=str(project),
    )
    try:
        return json.loads(r.stdout) if r.stdout.strip() else {"status": "error", "error": r.stderr[:200]}
    except Exception:
        return {"status": "error", "error": (r.stderr or r.stdout)[:200]}


def archive_ref(raw_key: str, ts: str) -> str:
    return f"refs/archive/raw-{raw_key}/{ts}"


def mark_dropped(project: Path, raw_key: str, reason: str, ref: str) -> list[str]:
    """Set raw/I-* docs to dropped with an evidence-bearing closeout_note."""
    import re
    note = (f"abandoned via pr-abandon: {reason}; archived_tip={ref}")
    changed = []
    pats = [
        project / "docs" / "B1-docs" / f"raw-{raw_key}" / "issue.md",
    ]
    pats += sorted((project / "docs" / "B2-docs").glob(f"**/raw-{raw_key}/issues/I-*.md"))
    for p in pats:
        if not p.is_file():
            continue
        s = p.read_text(encoding="utf-8")
        if "phase_state: dropped" not in s:
            s = re.sub(r"phase_state:\s*\S+", "phase_state: dropped", s, count=1)
        # closeout_note is a quoted scalar; replace or append in frontmatter.
        if re.search(r"^closeout_note:", s, re.M):
            s = re.sub(r"^closeout_note:.*$", f"closeout_note: '{note}'", s, count=1, flags=re.M)
        elif "---" in s:
            s = s.replace("---\n", f"---\ncloseout_note: '{note}'\n", 1)
        else:
            s = f"closeout_note: '{note}'\n" + s
        p.write_text(s, encoding="utf-8")
        changed.append(str(p.relative_to(project)))
    return changed


def run(raw_key: str, branch: str, reason: str, project: Path, dry_run: bool) -> int:
    if not reason.strip():
        print("[abandon] ERROR: --reason is mandatory (human judgment)", file=sys.stderr)
        return 2
    tip = _git(project, "rev-parse", branch)
    if tip.returncode != 0:
        print(f"[abandon] ERROR: branch not found: {branch}", file=sys.stderr)
        return 2
    tip_sha = tip.stdout.strip()
    ts = _dt.datetime.now(_dt.timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    ref = archive_ref(raw_key, ts)
    prs = find_prs(raw_key, project)
    print(f"[abandon] raw={raw_key} branch={branch} tip={tip_sha[:10]}")
    print(f"[abandon] platform PRs to close: {[(m.get('platform'), m.get('number')) for m in prs]}")
    print(f"[abandon] archive tip -> {ref}")
    print(f"[abandon] mark dropped, closeout_note reason: {reason}")
    if dry_run:
        print("[abandon] dry-run: no changes made")
        return 0
    # 1) close platform PRs (fail-closed on error)
    for m in prs:
        res = close_pr(str(m.get("platform")), str(m.get("number")), project)
        st = res.get("status")
        if st not in ("closed", "skipped", "already_closed"):
            print(f"[abandon] ERROR: close-pr failed on {m.get('platform')}#{m.get('number')}: {res}", file=sys.stderr)
            return 3
        print(f"[abandon] {m.get('platform')}#{m.get('number')}: {st}")
    # 2) archive the unmerged tip BEFORE deleting the branch
    ar = _git(project, "update-ref", ref, tip_sha)
    if ar.returncode != 0:
        print(f"[abandon] ERROR: archive ref failed: {ar.stderr.strip()}", file=sys.stderr)
        return 4
    print(f"[abandon] archived: {ref} -> {tip_sha[:10]}")
    # 3) mark docs dropped with evidence
    changed = mark_dropped(project, raw_key, reason, ref)
    print(f"[abandon] marked dropped: {len(changed)} doc(s)")
    # 4) only now delete the local branch (archive guarantees recoverability)
    de = _git(project, "branch", "-D", branch)
    if de.returncode != 0:
        print(f"[abandon] ERROR: branch delete failed (archive kept): {de.stderr.strip()}", file=sys.stderr)
        return 5
    print(f"[abandon] branch deleted: {branch} (recover from {ref})")
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--raw-key", required=True)
    ap.add_argument("--branch", required=True)
    ap.add_argument("--reason", required=True)
    ap.add_argument("--project", default=str(Path.cwd()))
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args()
    return run(a.raw_key, a.branch, a.reason, Path(a.project).resolve(), a.dry_run)


if __name__ == "__main__":
    raise SystemExit(main())
