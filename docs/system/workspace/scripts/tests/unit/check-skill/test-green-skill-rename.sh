#!/usr/bin/env bash
# AT for I-20261212T081731Z-A: GREEN skill rename completeness
set -uo pipefail
ROOT="$(git rev-parse --show-toplevel 2>/dev/null || pwd)"; cd "$ROOT"
fail=0
NEW="docs/system/workspace/skills/freely-test-GREEN-execution"
OLD="docs/system/workspace/skills/freely-test-execution"
if [ -f "$NEW/SKILL.md" ]; then echo "OK_NEW_DIR"; else echo "FAIL_NEW_DIR_MISSING"; fail=1; fi
if [ ! -d "$OLD" ]; then echo "OK_OLD_DIR_GONE"; else echo "FAIL_OLD_DIR_PRESENT"; fail=1; fi
if grep -q '^name: freely-test-GREEN-execution' "$NEW/SKILL.md" 2>/dev/null; then echo "OK_FRONTMATTER"; else echo "FAIL_FRONTMATTER"; fail=1; fi
if grep -q '"green": "freely-test-GREEN-execution"' docs/system/workspace/skills/skill-map.yaml 2>/dev/null; then echo "OK_SKILLMAP"; else echo "FAIL_SKILLMAP"; fail=1; fi
oldrefs="$(grep -rn "freely-test-execution" \
  docs/system/workspace/skills docs/system/workspace/agents \
  docs/system/workspace/scripts/runtime docs/system/workspace/scripts/worktree docs/system/workspace/scripts/quality \
  docs/system/workspace/three-loop-capability-lifecycle.md docs/system/workspace/skill-map.yaml \
  AGENTS.md templates 2>/dev/null || true)"
if [ -z "$oldrefs" ]; then echo "OK_NO_OLD_REF"; else echo "FAIL_OLD_REF_LEFT"; printf '%s\n' "$oldrefs" | head -20; fail=1; fi
if bin/check-skill-frontmatter >/dev/null 2>&1; then echo "OK_FRONTMATTER_GATE"; else echo "FAIL_FRONTMATTER_GATE"; fail=1; fi
if [ "$fail" -eq 0 ]; then echo "ALL_PASS"; else echo "SOME_FAIL"; fi
exit "$fail"
