# PRD: wt-adopt-pr empty clone url

- issue_id: I-20261212T071022Z-A

## 目标
同仓 PR（head_clone_url 为空）也能被 wt-adopt-pr 正确解析并接管。

## 非目标
不改变 PR 读取的 adapter 单一 owner 原则。

## 验收
stub 回归测试通过，base_ref=develop。
