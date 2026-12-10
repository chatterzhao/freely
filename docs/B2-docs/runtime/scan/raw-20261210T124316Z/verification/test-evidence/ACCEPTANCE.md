# Acceptance Evidence: I-20261210T124316Z-A

## RED (before implementation)

Unit fixture (real temp git repo, worktree directory deleted -> git marks prunable):
```
[FAIL] AT001 prunable worktree filtered out (got [.../ghost-raw-20990101T000000Z, .../valid-raw-20990102T000000Z])
[FAIL] AT002 find_worktree ignores ghost and keeps valid (ghost=.../ghost-raw-..., valid=...)
SUMMARY: 0 ok, 2 failed
```

E2E on develop project (no fix), real prunable registration with `raw-20990103T000000Z`:
```
ghost_items: 1
scan_rc=0 ghost_in_items=1
```

## GREEN (after implementation)

```
[ok] AT001 prunable worktree filtered out (got [.../proj, .../valid-raw-20990102T000000Z])
[ok] AT002 find_worktree ignores ghost and keeps valid (ghost=None, valid=.../valid-raw-20990102T000000Z)
SUMMARY: 2 ok, 0 failed
```

E2E on fix worktree:
```
ghost_items: 0
scan_rc=0 ghost_in_items=0
```

`freely check-cross-platform`: ok — no known cross-platform anti-pattern found.

Note: `git worktree prune` was run after each E2E case to restore clean registration state.
