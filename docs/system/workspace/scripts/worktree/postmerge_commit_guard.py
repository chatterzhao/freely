#!/usr/bin/env python3
"""postmerge_commit_guard.py — classify commits left on a branch after close.

Design (raw-20261114T065554Z)
----------------------------
`wt-close` used to treat ANY `develop..branch` commit as "the PR was never
merged". That is wrong for the common case where the PR *has* been merged and a
later commit was appended to the branch (e.g. a replica-state watermark written
after `pr-merge-guarded`). The old prompt told the operator to conclude "not
merged" and offered only `--force --discard-unmerged`, which silently destroys
correct work (R33.16 / PR #4442 + #4641).

The decision must rest on VERIFIABLE git facts, not on a free-text reason:

  scenario A  never_merged          -> no merge commit for this raw key in the
                                       target; keep the existing --force path.
  scenario B  post_merge_additions  -> the raw was merged; only allow discard
                                       when every appended commit is already
                                       equivalent in the target (patch-id), or
                                       when the work was explicitly extracted
                                       into another raw (checked by wt-close).

Output: one JSON object. No writes, no platform calls.
"""
from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
from pathlib import Path

RAW_KEY_RE = re.compile(r"\d{8}T\d{6}Z")


def git(root: str, *args: str) -> subprocess.CompletedProcess:
    return subprocess.run(
        ["git", "-C", root, *args], capture_output=True, text=True
    )


def out(root: str, *args: str) -> str:
    return git(root, *args).stdout.strip()


def classify(root: str, branch: str, target: str) -> dict:
    key_match = RAW_KEY_RE.search(branch)
    raw_key = key_match.group(0) if key_match else ""

    # Has this raw already been merged into the target? wt-close:198-201 already
    # used exactly this predicate for a different check.
    merge_count = out(root, "rev-list", target, "--merges",
                      "--grep", f"raw-{raw_key}", "--count") if raw_key else "0"
    raw_merge_found = merge_count.isdigit() and int(merge_count) > 0
    # raw-20261210T052725Z: a raw-key merge in develop does not prove THIS
    # branch was merged. A parallel implementation of the same raw can be the
    # one that landed. Prove ownership: the merge's second parent must be an
    # ancestor of this branch's tip. Without that, classify as a foreign merge
    # so wt-close never mislabels a duplicate as "own post-merge additions".
    own_merge = False
    if raw_merge_found:
        for merge_sha in out(root, "rev-list", target, "--merges",
                             "--grep", f"raw-{raw_key}").splitlines():
            if not merge_sha:
                continue
            parents = out(root, "show", "-s", "--format=%P", merge_sha).split()
            if len(parents) < 2:
                continue
            if git(root, "merge-base", "--is-ancestor", parents[1],
                   branch).returncode == 0:
                own_merge = True
                break
    has_merge = own_merge
    foreign_merge = raw_merge_found and not own_merge

    ahead = out(root, "rev-list", "--count", f"{target}..{branch}")
    ahead_n = int(ahead) if ahead.isdigit() else 0

    # git cherry is the standard patch-id equivalence test:
    #   "- <sha>" = an equivalent patch already exists upstream
    #   "+ <sha>" = no equivalent patch
    cherry_map: dict[str, bool] = {}
    for line in out(root, "cherry", target, branch).splitlines():
        if len(line) < 3 or line[0] not in "+-":
            continue
        cherry_map[line[2:].strip()] = line[0] == "-"

    # raw-20261211T071653Z: tree-level equivalence fallback. A branch left
    # behind by a parallel/cross-device merge can carry merge commits whose
    # tree is IDENTICAL to the target's (git diff target..branch is empty).
    # `git cherry` cannot see merge commits, so patch-id comparison marks them
    # NOT-EQUIV and wt-close refuses a zero-loss discard forever. When the two
    # trees match there is no content to lose: treat every appended commit as
    # equivalent and record the tree hashes as evidence.
    target_tree = out(root, "rev-parse", f"{target}^{{tree}}")
    branch_tree = out(root, "rev-parse", f"{branch}^{{tree}}")
    tree_equivalent = bool(target_tree) and target_tree == branch_tree

    commits = []
    shas = out(root, "rev-list", f"{target}..{branch}").splitlines()
    for sha in shas:
        if not sha:
            continue
        parents = out(root, "show", "-s", "--format=%P", sha)
        is_merge = len(parents.split()) >= 2
        subject = out(root, "show", "-s", "--format=%s", sha)
        # Merge commits and empty commits are absent from `git cherry`; treat
        # them conservatively as NOT equivalent UNLESS the whole tree matches
        # the target (zero content loss).
        equivalent = tree_equivalent or ((not is_merge) and cherry_map.get(sha, False))
        commits.append({
            "sha": sha,
            "subject": subject,
            "is_merge": is_merge,
            "equivalent_in_develop": equivalent,
            "equivalence_basis": "tree_identical" if tree_equivalent else "patch_id",
        })

    all_equivalent = (tree_equivalent or
                      (all(c["equivalent_in_develop"] for c in commits) if commits else True))
    scenario = ("post_merge_additions" if has_merge else
                "superseded_by_foreign_merge" if foreign_merge else "never_merged")

    # Scenario A keeps the original policy (an abandoned plan may be discarded
    # with a reason). Scenario B only allows a zero-loss discard; otherwise the
    # operator must land the work (follow-up PR) or extract it into a new raw.
    allow_discard = (not has_merge) or all_equivalent

    return {
        "project": str(Path(root).resolve()),
        "branch": branch,
        "target": target,
        "raw_key": raw_key,
        "has_merge": has_merge,
        "foreign_merge": foreign_merge,
        "ahead": ahead_n,
        "scenario": scenario,
        "commits": commits,
        "all_equivalent": all_equivalent,
        "target_tree": target_tree,
        "branch_tree": branch_tree,
        "tree_equivalent": tree_equivalent,
        "allow_discard": allow_discard,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--project", required=True, help="git worktree / repo root")
    parser.add_argument("--branch", required=True)
    parser.add_argument("--target", default="develop")
    args = parser.parse_args()

    if not git(args.project, "rev-parse", "--is-inside-work-tree").stdout.strip():
        print(json.dumps({"error": f"not a git work tree: {args.project}"}))
        return 2
    print(json.dumps(classify(args.project, args.branch, args.target),
                     ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
