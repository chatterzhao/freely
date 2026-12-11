# Implementation Decision Note: I-20261210T082916Z-A
- issue_id: I-20261210T082916Z-A
- verdict: pass

## decision
- decision: upsert 原地替换/追加单行；write_config_toml 只写一次；_toml_quote 转义 
	。

## why_this
- why_this: dict_to_toml 全量重写违反模板自述契约并丢操作者改动。

## alternatives_considered
- alternatives_considered: 引入 tomli_w 依赖（扩大依赖面，否决）；原地编辑（采纳）。

## boundary_non_goals
- boundary_non_goals: 不改 schema key/type 真源。

## residual_risk
- residual_risk: 原地匹配用行首 key= 模式，特殊格式（多行值）不在本项目 config 中使用。
