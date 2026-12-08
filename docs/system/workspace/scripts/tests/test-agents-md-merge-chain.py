#!/usr/bin/env python3
"""Generative AGENTS.md guidance consistency guard (raw-20261104T080152Z).

The `freely init` AGENTS.md generator has two truth sources that must agree with
docs/LAWS.md:

  * the inline heredoc appended by ``ensure_project_agents_md`` (runtime/freely)
  * ``docs/system/workspace/AGENTS.md.example`` (copied for brand-new projects)

LAWS.md:53 states ``test-pre-merge-*`` must NEVER be a develop merge source.
A stale inline template wrote ``合并链: fix/feature → test-pre-merge-* → develop``,
mis-teaching the workflow, and nothing guarded it. This test pins:

  check inline   : the generator's inline template has no `test-pre-merge → develop`
                   wrong chain, and DOES contain the guarded merge chain.
  check example  : AGENTS.md.example likewise.
  check skills   : every skill name referenced by the inline template exists under
                   docs/system/workspace/skills/.
  check testall  : this test itself is registered in bin/test-all (CORE + CI_CORE).

Reads only repository files. Exit 0 iff all requested checks pass.
"""
from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
PROJECT = HERE.parents[4]
SRC = PROJECT
for _i, _a in enumerate(sys.argv):
    if _a == "--source-dir" and _i + 1 < len(sys.argv):
        SRC = Path(sys.argv[_i + 1]).resolve()

RUNTIME = "docs/system/workspace/scripts/runtime/freely"
EXAMPLE = "docs/system/workspace/AGENTS.md.example"
TESTALL = "bin/test-all"
SKILLS_DIR = "docs/system/workspace/skills"

# Retired skill names, assembled from fragments so this detector does not itself
# trip the repo-wide "no ghost skill names" scan (test-guidance-text-single-source S9).
RETIRED = (
    "freely-" + "fix-execution",
    "freely-" + "feature-execution",
    "freely-" + "feat-execution",
)
GUARDED = ("pr-create-guarded", "pr-review-guarded", "pr-merge-guarded")
# A wrong merge-source claim: test-pre-merge ... arrow ... develop on one line.
WRONG_CHAIN = re.compile(r"test-pre-merge[\w*.-]*\s*(?:→|->)\s*develop")


def read(rel: str) -> str:
    return (SRC / rel).read_text(encoding="utf-8", errors="replace")


def extract_inline_template() -> str:
    text = read(RUNTIME)
    start = text.find("ensure_project_agents_md() {")
    if start < 0:
        raise SystemExit(f"[inline] FAIL — ensure_project_agents_md() not found in {RUNTIME}")
    end = text.find("\nensure_install_lifecycle_allowlist_file() {", start)
    if end < 0:
        end = text.find("\n}", start)
    if end < 0:
        raise SystemExit("[inline] FAIL — could not delimit ensure_project_agents_md body")
    return text[start:end]


def check_merge_chain(label: str, body: str) -> bool:
    ok = True
    m = WRONG_CHAIN.search(body)
    if m:
        print(f"[{label}] FAIL — wrong merge source claim: {m.group(0)!r}")
        ok = False
    missing = [g for g in GUARDED if g not in body]
    if missing:
        print(f"[{label}] FAIL — missing guarded merge chain token(s): {missing}")
        ok = False
    if ok:
        print(f"[{label}] ok — guarded merge chain correct, no test-pre-merge→develop")
    return ok


def check_retired(label: str, body: str) -> bool:
    hits = [n for n in RETIRED if n in body]
    if hits:
        print(f"[{label}] FAIL — retired skill name(s) present: {hits}")
        return False
    if "--skill" in body:
        print(f"[{label}] FAIL — legacy '--skill' flag present")
        return False
    print(f"[{label}] ok — no retired skill names / --skill")
    return True


def check_skills(body: str) -> bool:
    names = set(re.findall(r"freely-[A-Za-z0-9_-]+", body))
    skills = [n for n in names if n.endswith(("-execution", "-management", "-orchestrator"))]
    missing = []
    for n in sorted(skills):
        if not (SRC / SKILLS_DIR / n).is_dir():
            missing.append(n)
    if missing:
        print(f"[skills] FAIL — inline template references missing skill dir(s): {missing}")
        return False
    print(f"[skills] ok — {len(skills)} referenced skill(s) exist under {SKILLS_DIR}")
    return True


def check_testall() -> bool:
    try:
        text = read(TESTALL)
    except FileNotFoundError:
        print(f"[testall] FAIL — {TESTALL} not found")
        return False
    n = text.count("test-agents-md-merge-chain.py")
    if n >= 2:
        print(f"[testall] ok — registered in bin/test-all ({n} entries)")
        return True
    print(f"[testall] FAIL — test-agents-md-merge-chain.py not registered in CORE+CI_CORE ({n} entry)")
    return False


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="append", default=None,
                    choices=["inline", "example", "skills", "testall"])
    ap.add_argument("--verbose", "-v", action="store_true")
    args, _unknown = ap.parse_known_args()
    checks = args.check or ["inline", "example", "skills", "testall"]

    results: list[bool] = []
    inline_body = extract_inline_template()
    if "inline" in checks:
        results.append(check_merge_chain("inline", inline_body))
        results.append(check_retired("inline-retired", inline_body))
    if "example" in checks:
        example = read(EXAMPLE)
        results.append(check_merge_chain("example", example))
        results.append(check_retired("example-retired", example))
    if "skills" in checks:
        results.append(check_skills(inline_body))
    if "testall" in checks:
        results.append(check_testall())

    failed = results.count(False)
    if failed:
        print(f"SUMMARY: {failed} failed, {len(results) - failed} ok")
        return 1
    print(f"SUMMARY: all checks passed ({len(results)} ok)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
