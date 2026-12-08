# Tasks — raw-20261205T142407Z

- [x] T1 raw 物化、B1/B2 文档骨架
- [x] T2 RED：`test-merge-gate-projections.py` 在旧 gate 上 4 ok / 3 failed（AT-101-RED.log）
- [x] T3 实现：刷新 projection.lock；`pr-merge-guarded` 增加 dry-run/staged tree 投影校验
- [x] T4 GREEN：`test-merge-gate-projections.py` 7 ok / 0 failed；`projections verify` ok
- [ ] T5 全量 `bin/test-all --ci` 证据
- [ ] T6 独立评审 → PR → merge → wt-close
