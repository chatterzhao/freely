# PRD — I-20261202T060341Z-A

## 目标

消除 `test-ci-machine-independence.py` 在顶层 `test-all --ci` 中的嵌套全量运行，保持 CI_CORE 名单与断言强度不变，使 Windows 全量门禁不再因双跑负载产生假失败。

## 范围

- `bin/test-all`：仅对 `test-ci-machine-independence.py` 设置 `FREELY_AT_NESTED=1`。
- 不改测试脚本、不改 CI_CORE 名单、不放宽断言。

## 非目标

- 不重构 machine-independence 判据本身。
- 不调整其他 CI_CORE 成员的超时参数。
