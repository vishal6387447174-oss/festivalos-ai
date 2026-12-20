"""
Tests for Section 2 & Section 35: Prompt Registry (`prompt.md` & `MASTER_PROMPT.md`) behavior.
"""
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parent.parent


def test_prompt_registry_exists_and_has_mandatory_sections():
    prompt_md = ROOT / "prompt.md"
    master_md = ROOT / "MASTER_PROMPT.md"
    assert prompt_md.exists(), "prompt.md MUST exist in project root"
    assert master_md.exists(), "MASTER_PROMPT.md MUST exist in project root"

    content = prompt_md.read_text(encoding="utf-8")
    assert "# FESTIVALOS AI — PROMPT REGISTRY" in content
    assert "## Rules" in content
    assert "## PROMPT HISTORY" in content
    assert "### P-001" in content
    assert "Status:" in content
    assert "Affected modules:" in content


def test_prompt_registry_contains_no_secrets_or_api_keys():
    content = (ROOT / "prompt.md").read_text(encoding="utf-8")
    forbidden_patterns = [
        r"sk-[A-Za-z0-9]{20,}",
        r"AIza[0-9A-Za-z\-_]{30,}",
        r"FestOS@2027!",
        r"ghp_[A-Za-z0-9]{25,}",
    ]
    for pat in forbidden_patterns:
        assert not re.search(pat, content), f"Secret pattern {pat} leaked into prompt.md!"