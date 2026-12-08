# PRD: 平台配置漂移 fail-closed

close/reconcile 扫描 git remotes，对未配置平台报告 degraded/ok=false，避免单平台静默关闭。
