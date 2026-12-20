"""
Decision Memory Module for FESTIVALOS AI.
Retrieves contextual priors from historical incidents, recovery plans, approvals/rejections,
and solver outcomes without treating past decisions as unquestionable rules.
"""
from __future__ import annotations

from typing import Any, Dict, List


class DecisionMemoryEngine:
    def summarize_historical_context(self, past_decisions: List[Dict[str, Any]], incident_types: List[str]) -> Dict[str, Any]:
        if not past_decisions:
            return {
                "similar_cases_count": 0,
                "historical_approval_rate": None,
                "preferred_past_strategy": None,
                "advisory_note": "No prior historical decisions recorded yet. Evaluate strictly via current CP-SAT validation.",
                "requires_fresh_revalidation": True,
            }

        matching = [
            d for d in past_decisions
            if any(t.lower() in str(d.get("incident_type", "")).lower() for t in incident_types)
        ] or past_decisions[:5]

        approved = [d for d in matching if str(d.get("decision_status", "")).lower() == "approved"]
        strategy_counts: Dict[str, int] = {}
        for d in approved:
            st = d.get("chosen_strategy")
            if st:
                strategy_counts[st] = strategy_counts.get(st, 0) + 1

        top_strategy = max(strategy_counts, key=strategy_counts.get) if strategy_counts else None
        rate = round(len(approved) / float(len(matching)), 2) if matching else 0.0

        return {
            "similar_cases_count": len(matching),
            "historical_approval_rate": rate,
            "preferred_past_strategy": top_strategy,
            "advisory_note": (
                f"Found {len(matching)} historical decision record(s) (approval rate {int(rate * 100)}%). "
                "Historical context is advisory only — every new plan must be revalidated against current hard constraints."
            ),
            "requires_fresh_revalidation": True,
        }