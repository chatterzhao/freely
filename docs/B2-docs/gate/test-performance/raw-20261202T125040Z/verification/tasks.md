# Tasks — I-20261202T125040Z-A

- [x] T1 测量分层（unit 语料重复执行，单次约 6 分钟）
- [x] T2 新增 run_cached.sh（内容+依赖+环境指纹缓存）
- [x] T3 两个消费者接入缓存入口，RED probe 保持原始
- [x] T4 缓存语义回归测试 10/10
- [x] T5 性能对比验证（verify-perf.sh）：COLD 307s → WARM 31s，输出一致
- [x] T6 B1/B2 治理文档与 pre-tests
- [x] T7 test-pre-merge 采集 AT-001（10/10）/AT-002（69 ok/0 failed）/AT-003（276s 节省）证据
- [ ] T8 独立评审 → PR → merge → wt-close
