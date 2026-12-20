"""
Explainable AI Center Service (P-002 Section 2).
Answers the 7 decision-transparency questions strictly from real DB records,
live OR-Tools CP-SAT outputs, and validated agent runs.
"""
from __future__ import annotations

import json
from typing import Any, Dict, List
from sqlalchemy.orm import Session

from models.entities import AgentRun, Incident, IncidentImpact, RecoveryPlan, Risk
from services.early_warning_service import detect_early_warnings
from services.finance_service import compute_financial_summary
from services.scheduling_service import detect_live_schedule_conflicts


def build_explainable_briefing(db: Session, festival_id: int = 1) -> Dict[str, Any]:
    incidents = db.query(Incident).filter(Incident.festival_id == festival_id).order_by(Incident.id.desc()).all()
    open_incs = [i for i in incidents if i.status in ("open", "mitigating")]
    shown_incs = open_incs if open_incs else incidents[:8]
    inc_ids = [i.id for i in shown_incs]
    impacts = db.query(IncidentImpact).filter(IncidentImpact.incident_id.in_(inc_ids)).all() if inc_ids else []
    conflicts = detect_live_schedule_conflicts(db, festival_id)
    fin = compute_financial_summary(db, festival_id)
    risks = db.query(Risk).filter(Risk.festival_id == festival_id).all()
    warnings = detect_early_warnings(db, festival_id)

    # Latest recovery batch (up to 3 strategies)
    latest_plan = (
        db.query(RecoveryPlan).filter(RecoveryPlan.festival_id == festival_id)
        .order_by(RecoveryPlan.id.desc()).first()
    )
    batch_plans: List[RecoveryPlan] = []
    if latest_plan:
        batch_plans = (
            db.query(RecoveryPlan)
            .filter(RecoveryPlan.festival_id == festival_id, RecoveryPlan.batch_code == latest_plan.batch_code)
            .order_by(RecoveryPlan.strategy_code.asc()).all()
        )

    recommended = None
    if batch_plans:
        recommended = sorted(
            batch_plans,
            key=lambda p: (p.all_constraints_valid, p.events_preserved, -p.disruption_score, p.remaining_budget),
            reverse=True,
        )[0]

    # Latest orchestrator run agent cards (with explainability fields)
    latest_ar = (
        db.query(AgentRun).filter(AgentRun.festival_id == festival_id)
        .order_by(AgentRun.id.desc()).first()
    )
    agent_cards: List[Dict[str, Any]] = []
    if latest_ar:
        run_rows = (
            db.query(AgentRun)
            .filter(AgentRun.festival_id == festival_id, AgentRun.orchestrator_run_code == latest_ar.orchestrator_run_code)
            .order_by(AgentRun.id.asc()).all()
        )
        for r in run_rows:
            ex = json.loads(r.explainability_json or "{}")
            agent_cards.append({
                "agent_id": r.agent_id,
                "agent_name": r.agent_name,
                "priority_level": r.priority_level,
                "recommendation": r.recommendation,
                "supporting_evidence": json.loads(r.evidence_json or "[]"),
                "affected_entities": ex.get("affected_entities", []),
                "estimated_cost_inr": ex.get("estimated_cost_inr", 0),
                "expected_benefit": ex.get("expected_benefit", ""),
                "potential_risks": ex.get("potential_risks", []),
                "confidence_score": ex.get("confidence_score", round(1.0 - r.uncertainty_score, 2)),
                "uncertainty_score": r.uncertainty_score,
                "required_approval": ex.get("required_approval_role", "organizer") if r.requires_human_approval else "none",
                "requires_human_approval": r.requires_human_approval,
                "inference_source": r.inference_source,
            })

    # Per-event changes from recommended plan
    event_explanations = []
    if recommended:
        for a in json.loads(recommended.allocations_json or "[]"):
            if a.get("change_type") not in (None, "unchanged") or a.get("moved_venue") or a.get("moved_time") or not a.get("scheduled"):
                event_explanations.append({
                    "event_code": a["event_code"],
                    "event_name": a["event_name"],
                    "change_type": a.get("change_type", "changed"),
                    "original_venue": a.get("original_venue_name"),
                    "new_venue": a.get("venue_name"),
                    "original_time": a.get("original_time_label"),
                    "new_time": a.get("time_label"),
                    "status_after": a.get("status_after"),
                    "explanation": a.get("explanation") or a.get("unscheduled_reason") or "Adjusted to satisfy CP-SAT hard constraints.",
                })

    return {
        "authority_statement": "AI agents assist with analysis, coordination and explanation. Google OR-Tools CP-SAT and the 12 hard constraints remain authoritative; human approval is mandatory for consequential changes.",
        "seven_questions": {
            "what_happened": {
                "question": "What happened?",
                "summary": (
                    f"{len(open_incs)} open disruption(s) active across the festival."
                    if open_incs else
                    (f"{len(shown_incs)} recent disruption(s) recorded and recovered." if shown_incs else "Festival operating nominally at baseline with zero active incidents.")
                ),
                "incidents": [
                    {"code": i.code, "type": i.incident_type, "severity": i.severity, "status": i.status, "title": i.title}
                    for i in shown_incs
                ],
            },
            "affected_events_and_resources": {
                "question": "Which events and resources are affected?",
                "direct_impacts": [
                    {"entity_type": im.entity_type, "entity": im.entity_label, "financial_delta": im.financial_delta, "detail": im.description}
                    for im in impacts if im.impact_type == "direct"
                ],
                "cascading_impacts": [
                    {"entity_type": im.entity_type, "entity": im.entity_label, "financial_delta": im.financial_delta, "detail": im.description}
                    for im in impacts if im.impact_type == "cascading"
                ],
            },
            "why_current_plan_infeasible": {
                "question": "Why is the current plan no longer feasible?",
                "is_live_schedule_feasible": conflicts["all_constraints_valid"],
                "violation_count": conflicts["violation_count"],
                "violations": conflicts["violations"],
                "summary": (
                    "Current live schedule satisfies all 12 hard constraints."
                    if conflicts["all_constraints_valid"] else
                    f"Live schedule breaks {conflicts['violation_count']} hard-constraint check(s) listed below."
                ),
            },
            "alternatives_evaluated": {
                "question": "What alternatives were evaluated?",
                "batch_code": latest_plan.batch_code if latest_plan else None,
                "strategies": [
                    {
                        "plan_id": p.id, "plan_code": p.plan_code, "strategy_code": p.strategy_code,
                        "strategy_name": p.strategy_name, "solver_status": p.solver_status,
                        "is_proven_optimal": p.is_proven_optimal, "all_constraints_valid": p.all_constraints_valid,
                        "events_preserved": p.events_preserved, "completed_locked": p.completed_locked,
                        "events_moved_venue": p.events_moved_venue, "events_delayed": p.events_delayed,
                        "events_cancelled": p.events_cancelled, "total_spend": p.total_spend,
                        "additional_spend": p.additional_spend, "remaining_budget": p.remaining_budget,
                        "disruption_score": p.disruption_score, "status": p.status,
                    }
                    for p in batch_plans
                ],
            },
            "why_recommended": {
                "question": "Why was a particular alternative recommended?",
                "recommended_plan_code": recommended.plan_code if recommended else None,
                "recommended_strategy": recommended.strategy_name if recommended else None,
                "rationale": (
                    f"{recommended.strategy_name} ({recommended.plan_code}) passed all 12 hard constraints "
                    f"(solver: {recommended.solver_status}), preserves {recommended.events_preserved}/30 events "
                    f"with {recommended.completed_locked} completed event(s) locked, limits disruption score to "
                    f"{recommended.disruption_score}, and keeps INR {recommended.remaining_budget:,} remaining."
                    if recommended else
                    "No recovery batch has been generated yet. Trigger a disruption or run the recovery optimizer to evaluate alternatives."
                ),
                "event_change_explanations": event_explanations,
            },
            "financial_and_operational_consequences": {
                "question": "What are the financial and operational consequences?",
                "current_remaining_budget_inr": fin["remaining_budget"],
                "planned_remaining_spend_inr": fin["planned_remaining_spend"],
                "free_balance_inr": fin["free_unallocated_balance"],
                "recommended_total_spend_inr": recommended.total_spend if recommended else fin["planned_remaining_spend"],
                "recommended_additional_spend_inr": recommended.additional_spend if recommended else 0,
                "recommended_remaining_after_inr": recommended.remaining_budget if recommended else fin["free_unallocated_balance"],
                "operational_changes": {
                    "venue_relocations": recommended.events_moved_venue if recommended else 0,
                    "time_shifts": recommended.events_rescheduled_time if recommended else 0,
                    "volunteer_reassignments": recommended.volunteer_reassignments if recommended else 0,
                    "equipment_changes": recommended.equipment_changes if recommended else 0,
                    "cancellations": recommended.events_cancelled if recommended else 0,
                },
            },
            "remaining_risks": {
                "question": "What risks remain after applying the recommendation?",
                "open_risks": [
                    {"code": r.risk_code, "severity": r.severity, "category": r.category, "title": r.title, "mitigation": r.mitigation_recommendation}
                    for r in risks
                ],
                "early_warnings_count": warnings["total_warnings"],
                "top_early_warnings": warnings["warnings"][:6],
            },
        },
        "agent_recommendations": agent_cards,
    }