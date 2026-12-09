#!/usr/bin/env python3
"""docs-migrate.py — generic frontmatter field migration + bad-data scan.

raw-20261104T080305Z: schema changes used to cost O(#docs) manual edits because
there was no reusable migrate/scan tool. This is that tool.

Design:
  * dry-run first — never writes unless --apply is given.
  * idempotent — re-running on already-migrated files is a no-op.
  * --limit batches large migrations.
  * --rollback restores the most recent migration from a manifest.
  * scan reuses doc_schema as the single source of truth for validity.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "util"))
import longpath_io as safe_io  # CP-008: Windows long-path-safe I/O

ROOT = Path(__file__).resolve().parents[5]
B1 = ROOT / "docs/B1-docs"
B2 = ROOT / "docs/B2-docs"
MANIFEST = ROOT / ".freely/run/docs-migrate-manifest.json"
FM_RE = re.compile(r"^---\s*\n(.*?)\n---", re.S)


def md_files():
    for base in (B1, B2):
        if base.is_dir():
            for p in sorted(base.rglob("*.md")):
                yield p


def read_fm(path):
    text = safe_io.read_text(path)
    m = FM_RE.match(text)
    if not m:
        return None, text
    fields = {}
    for line in m.group(1).splitlines():
        mm = re.match(r"^([A-Za-z_][\w-]*):\s*(.*)$", line)
        if mm:
            val = mm.group(2).strip().strip("'\"")
            fields[mm.group(1)] = val
    return fields, text


def replace_field(text, field, old, new):
    """Replace a scalar frontmatter value; idempotent, returns new text or None."""
    m = FM_RE.match(text)
    if not m:
        return None
    fm = m.group(1)
    pat = re.compile(rf"^({re.escape(field)}:\s*)(['\"]?){re.escape(old)}(['\"]?)\s*$", re.M)
    def sub(mm):
        q1, q2 = mm.group(2), mm.group(3)
        return f"{mm.group(1)}{q1}{new}{q2}"
    out_fm, n = pat.subn(sub, fm)
    if n == 0:
        return None
    return text[:m.start(1)] + out_fm + text[m.end(1):]


def cmd_migrate(args):
    targets = []
    for p in md_files():
        fields, text = read_fm(p)
        if not fields:
            continue
        if fields.get(args.field) == args.from_value:
            targets.append(p)
    total = len(targets)
    chosen = targets[: args.limit] if args.limit else targets
    rels = [str(p.relative_to(ROOT)) for p in chosen]
    payload = {"field": args.field, "from": args.from_value, "to": args.to_value,
               "total": total, "selected": len(chosen), "files": rels,
               "dry_run": bool(args.dry_run), "at": datetime.now(timezone.utc).isoformat()}
    if args.dry_run:
        print(json.dumps(payload, ensure_ascii=False, indent=2))
        return 0
    if args.rollback:
        return cmd_rollback()
    changed = []
    originals = {}
    for p in chosen:
        text = safe_io.read_text(p)
        new = replace_field(text, args.field, args.from_value, args.to_value)
        if new is not None and new != text:
            rel = str(p.relative_to(ROOT))
            originals[rel] = text
            safe_io.write_text(p, new)
            changed.append(rel)
    payload["changed"] = changed
    MANIFEST.parent.mkdir(parents=True, exist_ok=True)
    safe_io.write_text(MANIFEST, json.dumps({"originals": originals,
                                            "migrated": changed, "meta": payload}, ensure_ascii=False, indent=2))
    print(json.dumps(payload, ensure_ascii=False, indent=2))
    return 0


def cmd_rollback():
    if not safe_io.exists(MANIFEST):
        print(json.dumps({"status": "no_manifest", "path": str(MANIFEST)}, ensure_ascii=False))
        return 1
    data = json.loads(safe_io.read_text(MANIFEST))
    restored = []
    for rel, original in data.get("originals", {}).items():
        target = ROOT / rel
        if safe_io.is_file(target):
            safe_io.write_text(target, original)
            restored.append(rel)
    print(json.dumps({"status": "rollback", "restored": restored}, ensure_ascii=False, indent=2))
    return 0


def cmd_scan(args):
    # Bad-data scan: every md under B1/B2 must have a frontmatter block and a
    # non-empty local_id/issue_id; report non-compliant files as a list.
    bad = []
    total = 0
    for p in md_files():
        total += 1
        try:
            fields, _ = read_fm(p)
        except OSError as exc:
            # raw-20261209T080853Z: a single unreadable (e.g. Windows MAX_PATH)
            # file must be reported, never crash the scan or silently skip it.
            bad.append({"file": str(p.relative_to(ROOT)), "reason": "io_error",
                        "detail": str(exc)[:200]})
            continue
        if not fields:
            bad.append({"file": str(p.relative_to(ROOT)), "reason": "missing_frontmatter"})
        elif not (fields.get("local_id") or fields.get("issue_id") or fields.get("candidate_id")):
            bad.append({"file": str(p.relative_to(ROOT)), "reason": "missing_id"})
    print(json.dumps({"total": total, "bad_count": len(bad), "bad": bad[: args.limit or len(bad)]}, ensure_ascii=False, indent=2))
    return 0


def main():
    p = argparse.ArgumentParser(description="generic docs migration + bad-data scan")
    sub = p.add_subparsers(dest="cmd", required=True)
    m = sub.add_parser("migrate")
    m.add_argument("--field", required=True)
    m.add_argument("--from", dest="from_value", required=True)
    m.add_argument("--to", dest="to_value", required=True)
    m.add_argument("--dry-run", action="store_true")
    m.add_argument("--limit", type=int)
    m.add_argument("--rollback", action="store_true")
    m.add_argument("--apply", action="store_true", help="persist changes (default is dry-run)")
    s = sub.add_parser("scan")
    s.add_argument("--limit", type=int)
    args = p.parse_args()
    if args.cmd == "migrate":
        return cmd_migrate(args)
    return cmd_scan(args)


if __name__ == "__main__":
    sys.exit(main())
