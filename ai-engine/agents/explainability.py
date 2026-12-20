"""
Explainability enrichment for every specialist AI recommendation (P-002 Section 2).
Derives affected entities, estimated cost, expected benefit, potential risks, and the
required human approval role deterministically from the sanitized operational snapshot.
AI output never overrides the CP-SAT engine; these fields only make the reasoning auditable.
"""
from __future__ import annotations

from typing import Any, Dict, List


def _closed_venues(snap):
    return [v for v in snap.get("venues", []) if v.get("status") != "open"]


def _at_risk_events(snap):
    return [e for e in snap.get("events", []) if e.get("at_risk")]


def derive_explainability(agent_id: str, snap: Dict[str, Any], payload: Dict[str, Any]) -> Dict[str, Any]:
    fin = snap.get("finance", {}) or {}
    relocation_unit = 2500
    affected: List[str] = []
    cost = 0
    benefit = ""
    risks: List[str] = []
    approval = "organizer"

    if agent_id in ("scheduling_agent", "crisis_response_agent", "chief_operations_agent"):
        ar = _at_risk_events(snap)
        affected = [f"event:{e['code']}" for e in ar] + [f"venue:{v['code']}" for v in _closed_venues(snap)]
        cost = len(ar) * relocation_unit
        benefit = f"Restores a feasible schedule for {len(ar)} at-risk event(s) while keeping completed events locked."
        risks = ["Some low-priority events may be cancelled if capacity or budget is insufficient."]
    elif agent_id == "financial_agent":
        affected = ["budget:festival_master"] + [f"sponsor:{s['code']}" for s in snap.get("sponsors", []) if s.get("status") == "withdrawn"]
        deficit = max(0, fin.get("planned_remaining_spend", 0) - fin.get("remaining_budget", 0))
        cost = 0
        benefit = (f"Closes a projected deficit of INR {deficit:,}." if deficit else
                   f"Protects INR {max(0, fin.get('free_unallocated_balance', 0)):,} of free headroom.")
        risks = ["Cost-minimizing plans may cancel more events.", "Vendor surcharges can vary by about 5%."]
        approval = "finance"
    elif agent_id == "volunteer_agent":
        absent = [v for v in snap.get("volunteers", []) if not v.get("is_available", True)]
        affected = [f"volunteer:{v['code']}" for v in absent]
        benefit = f"Re-covers shifts left open by {len(absent)} absent volunteer(s) using skill-matched replacements."
        risks = ["Higher per-volunteer workload, still capped at 12h by HC-03."]
    elif agent_id == "venue_agent":
        cv = _closed_venues(snap)
        affected = [f"venue:{v['code']}" for v in cv]
        displaced = [e for e in snap.get("events", []) if e.get("venue_id") in {v["id"] for v in cv} and e.get("status") not in ("Completed", "Cancelled")]
        affected += [f"event:{e['code']}" for e in displaced]
        cost = len(displaced) * relocation_unit
        benefit = f"Relocates {len(displaced)} displaced event(s) to capacity- and accessibility-compliant venues."
        risks = ["Remaining large halls become a single point of failure."]
    elif agent_id == "resource_agent":
        deg = [r for r in snap.get("equipment", []) if r.get("available_quantity", 0) < r.get("total_quantity", 0)]
        affected = [f"equipment:{r['code']}" for r in deg]
        benefit = "Prevents double-booking of reduced equipment pools (HC-04)."
        risks = ["Further faults would force staggering or cancellation of AV-heavy events."]
    elif agent_id == "crowd_agent":
        hot = snap.get("crowd", {}).get("congested_venues", [])
        affected = [f"venue:{n}" for n in hot]
        benefit = "Keeps occupancy under the 90% safety buffer."
        risks = ["Occupancy partly comes from synthetic demo modeling, not physical sensors."]
    elif agent_id == "risk_agent":
        hr = [r for r in snap.get("risks", []) if r.get("severity") in ("critical", "high")]
        affected = [f"risk:{r['risk_code']}" for r in hr]
        benefit = f"Assigns owners and mitigations to {len(hr)} high/critical risk(s)."
        risks = ["Rule thresholds are static; compound external events may exceed them."]
    elif agent_id == "transportation_agent":
        dr = [r for r in snap.get("transport_routes", []) if r.get("status") != "active"]
        affected = [f"route:{r['route_code']}" for r in dr]
        benefit = "Keeps attendee transit aligned with relocated venues."
        risks = ["Peak gate congestion during evening events."]
    elif agent_id == "accessibility_agent":
        acc = [e for e in snap.get("events", []) if e.get("accessibility_requirements")]
        affected = [f"event:{e['code']}" for e in acc[:10]]
        benefit = "Guarantees every relocated event keeps its accessibility features (HC-11)."
        risks = ["Fewer compliant venues narrows relocation options."]
    elif agent_id == "sponsor_agent":
        wd = [s for s in snap.get("sponsors", []) if s.get("status") == "withdrawn"]
        affected = [f"sponsor:{s['code']}" for s in wd]
        cost = sum(s.get("contribution_amount", 0) for s in wd)
        benefit = "Protects deliverables of remaining active sponsors."
        risks = ["Further withdrawals would force deeper cost cuts."]
        approval = "finance"
    elif agent_id == "communication_agent":
        affected = ["notifications:held_pending_approval"]
        benefit = "Ensures stakeholders receive consistent updates only after commit."
        risks = ["Delayed messaging while approval is pending."]

    return {
        "affected_entities": payload.get("affected_entities", affected),
        "estimated_cost_inr": int(payload.get("estimated_cost_inr", cost)),
        "expected_benefit": payload.get("expected_benefit", benefit or (payload.get("proposed_actions") or [""])[0]),
        "potential_risks": payload.get("potential_risks", risks or [payload.get("uncertainty_reason", "")]),
        "required_approval_role": payload.get("required_approval_role", approval),
    }