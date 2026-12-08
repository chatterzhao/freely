# ACP Implementation Contract (SDK / legacy)

Both implementations must satisfy the same client-visible contract. Differences
are declared explicitly below so they are never silently masked by fallback.

## Shared contract
- Accepts a JSON-RPC request on the ACP socket and returns a well-formed response.
- initialize / session/load / session/prompt behave consistently for the common path.
- Every session records `acp_impl` (sdk|legacy) in session metadata + structured log.
- Errors surface with an explicit `error_code` — never a silent success.

## Declared differences (显式声明差异)
| aspect | sdk (acp_bridge_v2.py) | legacy (acp-bridge.py) |
|--------|------------------------|------------------------|
| transport | agent-client-protocol SDK | hand-rolled JSON-RPC |
| permission mode | from slot settings | same env flags |
| acp_impl value | `sdk` | `legacy` |
| fallback | not applicable (authoritative) | used only on sdk **unavailable** (never on call failure) |

## Fallback policy
- **unavailable** (SDK ImportError / binary missing): allowed fallback to legacy,
  emit structured alert `{reason, fallback_to: legacy}` + `acp_fallback` metric.
- **call_failure** (SDK present but errored / v2 entry missing): MUST surface with
  a non-zero error code and a clear message; NO silent fallback. Operator may
  explicitly opt into legacy via `FREELY_ACP_USE_SDK=0`.

## Tests
- test-acp-bridge-impl-id.py — acp_impl recorded in metadata + log
- test-acp-bridge-failure-classification.py — unavailable vs call_failure
- test-acp-bridge-fallback-alert.py — structured alert + metric
- test-acp-bridge-contract.py — this contract document + both implementations declared
