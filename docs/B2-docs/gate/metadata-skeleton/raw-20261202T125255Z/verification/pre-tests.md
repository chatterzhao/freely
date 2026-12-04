# Pre-Tests — I-20261202T125255Z-A
- issue_id: I-20261202T125255Z-A

## Acceptance Items

### acceptance-1
- id: AT-001
- requirement: 骨架生成满足门禁字段/章节，漂移检查准确，sync 一键修复且保留正文
- testing_layer: integration
- target_environment: test-pre-merge-20261202T125255Z-meta-scaffold
- test_command: python3 docs/system/workspace/scripts/tests/test-meta-scaffold.py
- expected_output: "SUMMARY: 13 ok, 0 failed"
- expected_RED_output: 实现前无 meta 工具，测试 import 失败 rc=1
- actual_RED_output: 本轮四次收口均因手改 frontmatter 不同步 body 表、写错 kind、漏 IDN 字段被门禁拦截
- actual_output: "SUMMARY: 13 ok, 0 failed；骨架校验/漂移检测/sync 修复/非法 kind 检测全部通过"
- red-green-status: green
- status: pass
- evidence_file: docs/B2-docs/gate/metadata-skeleton/raw-20261202T125255Z/verification/test-evidence/AT-001-scaffold.log
- promotion_gate: develop_merge

### acceptance-2
- id: AT-002
- requirement: freely meta 入口可用（scaffold/check/sync），默认 check 零误报
- testing_layer: integration
- target_environment: test-pre-merge-20261202T125255Z-meta-scaffold
- test_command: bash bin/freely meta check --project .
- expected_output: "[meta check] checked N docs, 0 problem(s)"
- expected_RED_output: 默认 check 把存量历史数据误报为漂移
- actual_RED_output: 初版默认扫描 1742 文档报 832 个存量漂移（已修正为只检查脚手架文档）
- actual_output: "freely meta check --project . → checked 1743 docs, 0 problems；scaffold/sync 入口可用"
- red-green-status: green
- status: pass
- evidence_file: docs/B2-docs/gate/metadata-skeleton/raw-20261202T125255Z/verification/test-evidence/AT-002-entry.log
- promotion_gate: develop_merge

### acceptance-3
- id: AT-003
- requirement: 全量门禁不降——CI_CORE 69 成员，`bin/test-all --ci` 69 ok/0 failed
- testing_layer: end-to-end
- target_environment: test-pre-merge-20261202T125255Z-meta-scaffold
- test_command: bash bin/test-all --ci
- expected_output: "SUMMARY: 69 ok, 0 failed"
- expected_RED_output: 断言被删或成员变化
- actual_RED_output: 未采集
- actual_output: "SUMMARY: 69 ok, 0 failed, known-broken=602；CI_CORE 69 成员不变，断言未删（HEAD/SHA 绑定见 test-gate.env）"
- red-green-status: green
- status: pass
- evidence_file: docs/B2-docs/gate/metadata-skeleton/raw-20261202T125255Z/verification/test-evidence/AT-003-full.log
- promotion_gate: develop_merge
