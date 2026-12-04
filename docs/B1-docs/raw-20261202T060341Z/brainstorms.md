# Brainstorms — raw-20261202T060341Z

## 根因

`test-ci-machine-independence.py` 的递归保护 `FREELY_AT_NESTED=1` 只由它传给内层 `test-all --ci`；顶层被 `bin/test-all` 调用时没有该变量，于是再启动一次完整 `test-all --ci`。在 Windows/Git Bash 上 CI_CORE 被跑两遍，嵌套负载放大了 60s 超时和竞态，导致 obs-ops prune、t-projection-01、t-exit-04、t-lock-04 等本可单独 GREEN 的用例在完整门禁中假失败。

## 方案

- A（采用）：`bin/test-all` 运行该 AT 时设置 `FREELY_AT_NESTED=1`，让顶层测试走递归保护分支。顶层 `test-all --ci` 本身就是“whole verified subset green”的验证，嵌套副本不增加判据，只增加抖动。
- B（否决）：删除该 AT 或移出 CI_CORE —— 违反 S8「不得移除已有成员」。
- C（否决）：单独开慢 lane 跑嵌套验证 —— 增加维护面，当前无新增判据。

## 决策

采用 A；CI_CORE 名单与计数不变，断言强度不变。
