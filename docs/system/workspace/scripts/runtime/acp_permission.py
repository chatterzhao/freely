"""Permission-mechanism decision helper (raw-20261209T080723Z).

Kept separate so acp-bridge.py stays under the 1000-line script limit.
"""

def should_set_mode(permission_mechanism, acp_bin):
    """Honour registry permission.mechanism; fall back to binary-name check."""
    if permission_mechanism:
        return permission_mechanism == "session_set_mode"
    return "claude-agent-acp" in acp_bin or acp_bin == "claude-agent-acp"
