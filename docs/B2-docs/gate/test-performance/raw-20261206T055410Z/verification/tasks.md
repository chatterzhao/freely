# Tasks — I-20261206T055410Z-A

- [x] T1 B1 交叉搜索：确认 raw-20261202T125040Z 只修第一轮 GREEN 缓存，RED probe 全跑未被覆盖。
- [x] T2 RED：`test-tdd-probe-filter.py` 在旧代码上 6 ok / 1 failed（AT-001-RED.log）。
- [x] T3 实现：probe 调用加 `zz-probe` filter；注释补充与 125040Z 分工（test-runtime-tdd-evidence.py）。
- [x] T4 GREEN：`test-tdd-probe-filter.py` 7 ok / 0 failed（AT-001.log）。
- [x] T5 验证 filter 语义：`run.sh zz-probe` 只跑 1 个测试、rc=1、含 "probe fails on purpose"。
- [x] T6 注册：`bin/test-all` 的 CORE 与 CI_CORE 都加入 test-tdd-probe-filter.py。
- [x] T7 B2 治理文档：prd / pre-tests / tasks / IDN / review / issue-bound brainstorm 齐备。
- [ ] T8 全量端到端绿：待本机 python 启动恢复正常后重跑 `bin/test-all --ci`（环境阻塞，非代码问题）。
