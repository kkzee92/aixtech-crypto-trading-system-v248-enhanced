"""Context redactor for AI-agent harness patterns (v248, inspired by zeekiankok92)."""

from typing import Any, Dict


class ContextRedactor:
    """Redacts sensitive fields before passing snapshots to agents or logs."""

    SENSITIVE_KEYS = {"api_key", "secret", "password", "private_key", "balance_exact", "account_id"}

    def redact(self, data: Dict[str, Any]) -> Dict[str, Any]:
        redacted = {}
        for k, v in data.items():
            if k.lower() in self.SENSITIVE_KEYS or "key" in k.lower() or "secret" in k.lower():
                redacted[k] = "***REDACTED***"
            else:
                redacted[k] = v
        return redacted
