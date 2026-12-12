#!/usr/bin/env python3
"""DEPRECATED: Use `bin/issue-sync batch` instead.

raw-20261212T045433Z §C5: what used to follow the redirect was ~140 lines of
unreachable code that hard-coded `platform_ids.github` / `primary_platform:
github` and drove the issue-create CLI itself. It could never run (the
`sys.exit` above already ended the process), but it kept a stale second
implementation of platform creation in the tree — the exact drift this
umbrella is about. The live path is `bin/issue-sync batch`, which is
role-aware and writes through the adapter.
"""
import sys, os, subprocess

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.exit(subprocess.call([os.path.join(ROOT, "bin", "issue-sync"), "batch"]))
