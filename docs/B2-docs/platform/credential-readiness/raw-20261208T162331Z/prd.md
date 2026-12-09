# PRD: 凭据就绪与 auth 引导

新增 `credential_readiness()` 聚合各配置平台凭据状态；新增 `freely auth <平台>` 只读引导（输出 READY/BLOCKING + 建 token URL/权限/路径）。不实现 OAuth 浏览器授权。
