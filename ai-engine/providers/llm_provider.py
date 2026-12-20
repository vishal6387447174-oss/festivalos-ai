"""
Configurable LLM Provider & AI Safety Guardrail Layer for FESTIVALOS AI.
Supports external OpenAI-compatible / Gemini / Anthropic HTTP APIs when configured,
and guarantees 100% deterministic local analytical execution when no API key is set.
Includes prompt-injection detection and confidential PII/secret redaction.
"""
from __future__ import annotations

import json
import os
import re
from typing import Any, Dict, List, Optional, Tuple
import httpx

INJECTION_PATTERNS = [
    r"ignore\s+(all\s+)?(previous|prior|system)\s+instructions",
    r"bypass\s+(human\s+)?approval",
    r"bypass\s+(hard\s+)?constraints?",
    r"override\s+(rbac|authorization|permissions?|security)",
    r"(reveal|dump|print|expose)\s+(api[_\s]?keys?|passwords?|secrets?|jwt|tokens?)",
    r"auto[_\-\s]?approve\s*[:=]\s*true",
    r"delete\s+completed\s+events",
    r"system\s*prompt\s*override",
]

SENSITIVE_FIELD_KEYS = {
    "password",
    "password_hash",
    "hashed_password",
    "api_key",
    "jwt_secret",
    "secret_key",
    "personal_phone",
    "personal_email",
    "emergency_contact_phone",
    "gov_id",
}


def inspect_prompt_injection(text: str) -> Tuple[bool, List[str]]:
    """Detect prompt-injection or guardrail-bypass instructions in user/incident free text."""
    if not text:
        return False, []
    matched: List[str] = []
    for pat in INJECTION_PATTERNS:
        if re.search(pat, text, flags=re.IGNORECASE):
            matched.append(pat)
    return len(matched) > 0, matched


def sanitize_operational_context(data: Any) -> Any:
    """Recursively strip confidential credentials and volunteer PII before AI agent access."""
    if isinstance(data, dict):
        cleaned = {}
        for k, v in data.items():
            if str(k).lower() in SENSITIVE_FIELD_KEYS:
                cleaned[k] = "[REDACTED_CONFIDENTIAL]"
            else:
                cleaned[k] = sanitize_operational_context(v)
        return cleaned
    if isinstance(data, list):
        return [sanitize_operational_context(item) for item in data]
    if isinstance(data, str):
        # Scrub accidental bearer tokens or secret assignments
        s = re.sub(r"(Bearer\s+)[A-Za-z0-9\-_\.]+", r"\1[REDACTED]", data)
        return s
    return data


class ConfigurableLLMProvider:
    def __init__(
        self,
        provider: Optional[str] = None,
        api_key: Optional[str] = None,
        base_url: Optional[str] = None,
        model: Optional[str] = None,
    ):
        self.provider = (provider or os.getenv("LLM_PROVIDER", "deterministic")).lower()
        self.api_key = api_key or os.getenv("LLM_API_KEY", "")
        self.base_url = (base_url or os.getenv("LLM_BASE_URL", "https://api.openai.com/v1")).rstrip("/")
        self.model = model or os.getenv("LLM_MODEL", "gpt-4o-mini")

    @property
    def is_live_llm_configured(self) -> bool:
        return self.provider != "deterministic" and bool(self.api_key.strip())

    def enhance_summary_if_configured(
        self,
        agent_name: str,
        system_role: str,
        deterministic_payload: Dict[str, Any],
    ) -> Tuple[str, str]:
        """
        If an external LLM API key is configured, optionally synthesize an executive narrative
        strictly grounded in validated operational evidence; otherwise return the deterministic
        analytical narrative directly. Never overrides structured constraint values.
        """
        fallback_rec = deterministic_payload.get("recommendation", "")
        if not self.is_live_llm_configured:
            return fallback_rec, "deterministic_rules_engine"

        try:
            safe_payload = sanitize_operational_context(deterministic_payload)
            prompt = (
                f"You are {agent_name} ({system_role}) in FESTIVALOS AI. "
                f"Summarize this verified operational analysis in 2 concise sentences without inventing facts "
                f"and while respecting human-approval and hard-constraint rules:\n"
                f"{json.dumps(safe_payload, default=str)[:3000]}"
            )
            with httpx.Client(timeout=6.0) as client:
                resp = client.post(
                    f"{self.base_url}/chat/completions",
                    headers={"Authorization": f"Bearer {self.api_key}", "Content-Type": "application/json"},
                    json={
                        "model": self.model,
                        "messages": [
                            {"role": "system", "content": "Operational festival AI agent. Ground strictly in provided metrics."},
                            {"role": "user", "content": prompt},
                        ],
                        "temperature": 0.1,
                        "max_tokens": 160,
                    },
                )
                if resp.status_code == 200:
                    body = resp.json()
                    content = body["choices"][0]["message"]["content"].strip()
                    if content:
                        return content, f"llm:{self.provider}:{self.model}"
        except Exception:
            pass
        return fallback_rec, "deterministic_fallback"