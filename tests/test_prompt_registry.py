"""
Tests for Prompt Registry (`prompt.md` & `PROMPTS.md`) integrity and secret safety.
"""
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parent.parent


def test_prompt_registry_exists_and_has_mandatory_sections():
    prompt_md = ROOT / "prompt.md"
    prompts_md = ROOT / "PROMPTS.md"
    assert prompt_md.exists(), "prompt.md MUST exist in project root"
    assert prompts_md.exists(), "PROMPTS.md MUST exist in project root"

    content = prompt_md.read_text(encoding="utf-8")
    assert "## Rules" in content
    assert "## PROMPT HISTORY" in content
    assert "### P-001" in content
    assert "Status:" in content
    assert "Affected modules:" in content


def test_prompt_registry_contains_no_secrets_or_api_keys():
    for fname in ("prompt.md", "PROMPTS.md"):
        content = (ROOT / fname).read_text(encoding="utf-8")
        for pat in (r"sk-[A-Za-z0-9]{20,}", r"AIza[0-9A-Za-z\-_]{30,}", r"ghp_[A-Za-z0-9]{25,}"):
            assert not re.search(pat, content), f"Secret pattern {pat} leaked into {fname}!"
