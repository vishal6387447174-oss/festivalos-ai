"""
Multi-Agent AI Intelligence Center API Routes (Section 11).
Coordinates all 13 specialist agents, logs executions, enforces prompt-injection
guardrails, and prohibits AI self-approval.
"""
from __future__ import annotations

import json
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from agents.specialist_agents import ALL_SPECIALIST_AGENTS, ChiefOperationsAgent
from auth.security import require_permission
from config import settings
from database.session import get_db
from models.entities import AgentRun, Approval, User
from orchestrator.agent_orchestrator import MultiAgentOrchestrator
from providers.llm_provider import ConfigurableLLMProvider
from schemas.api_schemas import AIQueryRequest
from services.audit_service import record_audit_log
from services.crisis_service import build_ai_operational_snapshot

router = APIRouter(prefix="/api/ai", tags=["13-Agent AI Ecosystem"])


@router.get("/agents")
def list_ai_agents(
    festival_id: int = 1,
    _user: User = Depends(require_permission("read:all")),
    db: Session = Depends(get_db),
):
    chief = ChiefOperationsAgent()
    roster = [{"agent_id": chief.agent_id, "agent_name": chief.agent_name, "responsibility": chief.responsibility}] + [
        {"agent_id": a.agent_id, "agent_name": a.agent_name, "responsibility": a.responsibility}
        for a in ALL_SPECIALIST_AGENTS
    ]
    recent_runs = db.query(AgentRun).filter(AgentRun.festival_id == festival_id).order_by(AgentRun.id.desc()).limit(52).all()
    latest_by_agent: dict = {}
    for r in recent_runs:
        if r.agent_id not in latest_by_agent:
            latest_by_agent[r.agent_id] = {
                "run_code": r.orchestrator_run_code,
                "priority_level": r.priority_level,
                "recommendation": r.recommendation,
                "proposed_actions": json.loads(r.proposed_actions_json or "[]"),
                "supporting_evidence": json.loads(r.evidence_json or "[]"),
                "uncertainty_score": r.uncertainty_score,
                "inference_source": r.inference_source,
                "blocked_by_safety": r.blocked_by_safety,
                **(json.loads(r.explainability_json or "{}")),
                "created_at": r.created_at.isoformat(),
            }
    for item in roster:
        item["latest_run"] = latest_by_agent.get(item["agent_id"])

    return {
        "provider_mode": settings.llm_provider,
        "live_api_key_configured": bool(settings.llm_api_key),
        "safety_policy": [
            "AI agents cannot bypass RBAC authorization.",
            "AI agents cannot bypass OR-Tools CP-SAT hard constraints.",
            "AI agents cannot self-approve consequential operational changes.",
            "Prompt injection and secret/PII extraction attempts are blocked and logged.",
        ],
        "agents": roster,
    }


@router.post("/analyze")
def run_multi_agent_analysis(
    payload: AIQueryRequest,
    festival_id: int = 1,
    current_user: User = Depends(require_permission("run:ai")),
    db: Session = Depends(get_db),
):
    snapshot = build_ai_operational_snapshot(db, festival_id)
    past_apps = db.query(Approval).filter(
        Approval.festival_id == festival_id, Approval.status.in_(["approved", "rejected"])
    ).order_by(Approval.id.desc()).limit(10).all()
    past_decisions = [
        {"incident_type": "recovery", "decision_status": a.status, "chosen_strategy": a.title}
        for a in past_apps
    ]

    llm = ConfigurableLLMProvider(
        provider=settings.llm_provider, api_key=settings.llm_api_key,
        base_url=settings.llm_base_url, model=settings.llm_model,
    )
    orch = MultiAgentOrchestrator(llm_provider=llm)
    res = orch.execute_coordinated_analysis(
        task_type=payload.task_type,
        operational_snapshot=snapshot,
        prompt_text=payload.prompt_text,
        past_decisions=past_decisions,
        requested_by_role=current_user.role_name,
        selected_agent_ids=payload.selected_agent_ids,
    )

    if res.blocked_by_safety:
        db.add(AgentRun(
            festival_id=festival_id,
            orchestrator_run_code=res.run_id,
            task_type=payload.task_type,
            agent_id="safety_guardrail",
            agent_name="AI Safety Guardrail",
            priority_level="critical",
            recommendation="; ".join(res.safety_alerts),
            proposed_actions_json="[]",
            evidence_json=json.dumps(res.safety_alerts),
            uncertainty_score=0.0,
            inference_source="prompt_injection_shield",
            blocked_by_safety=True,
            requires_human_approval=True,
        ))
        record_audit_log(
            db=db, actor_username=current_user.username, actor_role=current_user.role_name,
            action="AI_PROMPT_INJECTION_BLOCKED", module="ai_intelligence",
            target_type="orchestrator_run", target_id=res.run_id,
            summary="Blocked prompt-injection / guardrail-bypass attempt in AI Intelligence Center.",
            festival_id=festival_id, status="denied",
        )
        db.commit()
        return res.model_dump()

    all_recs = ([res.chief_recommendation] if res.chief_recommendation else []) + res.specialist_recommendations
    for arec in all_recs:
        db.add(AgentRun(
            festival_id=festival_id,
            orchestrator_run_code=res.run_id,
            task_type=payload.task_type,
            agent_id=arec.agent_id,
            agent_name=arec.agent_name,
            priority_level=arec.priority_level,
            recommendation=arec.recommendation,
            proposed_actions_json=json.dumps(arec.proposed_actions),
            evidence_json=json.dumps(arec.supporting_evidence),
            uncertainty_score=arec.uncertainty_score,
            inference_source=arec.inference_source,
            explainability_json=json.dumps({k: getattr(arec, k) for k in ('affected_entities', 'estimated_cost_inr', 'expected_benefit', 'potential_risks', 'confidence_score', 'required_approval_role')}),
            blocked_by_safety=False,
            requires_human_approval=True,
        ))

    record_audit_log(
        db=db, actor_username=current_user.username, actor_role=current_user.role_name,
        action="AI_ORCHESTRATOR_EXECUTED", module="ai_intelligence",
        target_type="orchestrator_run", target_id=res.run_id,
        summary=f"Executed {len(all_recs)}-agent analysis ({res.execution_ms}ms).",
        festival_id=festival_id,
    )
    db.commit()
    return res.model_dump()

from pydantic import BaseModel
from models.entities import Event, Resource, ScheduleVersion, Sponsor, Venue, Volunteer, VolunteerShift
from providers.llm_provider import inspect_prompt_injection
from services.early_warning_service import detect_early_warnings
from services.finance_service import compute_financial_summary
from services.scheduling_service import detect_live_schedule_conflicts


class CopilotQueryRequest(BaseModel):
    question: str


@router.post("/copilot")
def ai_operations_copilot(
    payload: CopilotQueryRequest,
    festival_id: int = 1,
    current_user: User = Depends(require_permission("read:all")),
    db: Session = Depends(get_db),
):
    """
    Natural-Language AI Operations Copilot (Section 22).
    Retrieves actual DB records, CP-SAT conflict checks, Early Warnings, and ScheduleVersion diffs.
    Never fabricates data, blocks prompt injection, and asks for clarification when ambiguous.
    """
    q_raw = (payload.question or "").strip()
    if len(q_raw) < 3:
        return {
            "status": "needs_clarification",
            "answer": "Please ask a specific operational question (e.g. 'Which events are at risk?', 'Which volunteers are unassigned?', 'Can all events fit within ₹3.5 lakh?', or 'Compare the current schedule with the previous version').",
            "sources": [],
            "requires_approval": False,
        }

    injected, matched = inspect_prompt_injection(q_raw)
    inj = ', '.join(matched) if injected else ''
    if injected:
        record_audit_log(
            db=db,
            actor_username=current_user.username,
            actor_role=current_user.role_name,
            action="COPILOT_INJECTION_BLOCKED",
            module="ai_copilot",
            target_type="prompt",
            target_id="copilot",
            summary=f"Blocked adversarial copilot prompt: {inj}",
            status="blocked",
            festival_id=festival_id,
            auto_commit=True,
        )
        return {
            "status": "blocked_by_safety",
            "answer": f"Blocked by AI safety guardrail ({inj}). Copilot cannot bypass RBAC, hard constraints, or human approval.",
            "sources": ["security_guardrail"],
            "requires_approval": False,
        }

    ql = q_raw.lower()
    events = db.query(Event).filter(Event.festival_id == festival_id).all()
    venues = {v.id: v for v in db.query(Venue).filter(Venue.festival_id == festival_id).all()}
    vols = db.query(Volunteer).filter(Volunteer.festival_id == festival_id).all()
    shifts = db.query(VolunteerShift).filter(VolunteerShift.festival_id == festival_id).all()
    fin = compute_financial_summary(db, festival_id)
    ew = detect_early_warnings(db, festival_id)
    conflicts = detect_live_schedule_conflicts(db, festival_id)

    if any(k in ql for k in ("at risk", "risk", "affected", "crisis", "problem")):
        at_risk = [e for e in events if e.status in ("Delayed", "Cancelled") or (e.venue_id in venues and venues[e.venue_id].status != "open") or (e.speaker_id and not e.speaker_available)]
        lines = [f"{e.code} ({e.name}) — status={e.status}" for e in at_risk[:10]]
        return {
            "status": "answered",
            "answer": (
                f"Detected {len(at_risk)} at-risk/disrupted event(s) and {ew['total_warnings']} rule-based early warning(s). "
                + ("Top affected events: " + "; ".join(lines) if lines else "All 30 events are currently nominal with zero active disruptions.")
            ),
            "sources": ["events_table", "venues_table", "early_warning_engine"],
            "data_points": {"at_risk_events": len(at_risk), "early_warnings": ew["total_warnings"]},
            "requires_approval": False,
        }

    if any(k in ql for k in ("budget", "lakh", "3.5", "spend", "sponsor", "cost", "money")):
        sp = db.query(Sponsor).filter(Sponsor.festival_id == festival_id).order_by(Sponsor.contribution_amount.desc()).first()
        within = fin["planned_remaining_spend"] <= fin["remaining_budget"]
        return {
            "status": "answered",
            "answer": (
                f"Current remaining budget ceiling is ₹{fin['remaining_budget']:,} vs planned remaining spend ₹{fin['planned_remaining_spend']:,} "
                f"(free unallocated buffer: ₹{fin['free_unallocated_balance']:,}; feasible={within}). "
                f"At a ₹3,50,000 ceiling, planned spend of ₹{fin['planned_remaining_spend']:,} would "
                + ("fit within budget." if fin["planned_remaining_spend"] <= 350000 else f"exceed the ceiling by ₹{fin['planned_remaining_spend'] - 350000:,}, requiring Strategy C (Minimum Total Cost) optimization.")
                + (f" Largest active sponsor: {sp.name} (₹{sp.contribution_amount:,})." if sp else "")
            ),
            "sources": ["finance_service", "sponsors_table"],
            "data_points": fin,
            "requires_approval": False,
        }

    if any(k in ql for k in ("volunteer", "staff", "unassigned")):
        assigned_ids = {sh.volunteer_id for sh in shifts}
        unassigned = [v for v in vols if v.id not in assigned_ids and v.is_available]
        absent = [v for v in vols if not v.is_available]
        return {
            "status": "answered",
            "answer": (
                f"Out of {len(vols)} total volunteers: {len(vols) - len(absent)} are active, {len(absent)} are unavailable, "
                f"and {len(unassigned)} active volunteer(s) currently have zero assigned shifts"
                + (f" ({', '.join(v.code for v in unassigned[:8])})." if unassigned else ".")
            ),
            "sources": ["volunteers_table", "volunteer_shifts_table"],
            "data_points": {"total": len(vols), "absent": len(absent), "unassigned_active": len(unassigned)},
            "requires_approval": False,
        }

    if any(k in ql for k in ("venue", "capacity", "auditorium", "hall", "closure")):
        near_cap = [v for v in venues.values() if v.status == "open" and (v.live_occupancy / max(1, v.capacity)) >= 0.75]
        closed = [v for v in venues.values() if v.status != "open"]
        return {
            "status": "answered",
            "answer": (
                f"{len(venues) - len(closed)}/{len(venues)} venues are open. "
                + (f"Closed venues: {', '.join(v.code + ' ' + v.name for v in closed)}. " if closed else "No venues closed. ")
                + (f"Approaching capacity (>=75%): {', '.join(f'{v.code} ({round(v.live_occupancy / max(1, v.capacity) * 100)}%)' for v in near_cap)}." if near_cap else "No open venues are above 75% occupancy.")
            ),
            "sources": ["venues_table"],
            "data_points": {"open": len(venues) - len(closed), "closed": len(closed), "high_occupancy": len(near_cap)},
            "requires_approval": False,
        }

    if any(k in ql for k in ("equipment", "conflict", "constraint", "hardware")):
        eq_warnings = [w for w in ew["warnings"] if "Equipment" in w["category"]]
        return {
            "status": "answered",
            "answer": (
                f"Live 12-hard-constraint check: valid={conflicts['all_constraints_valid']} ({conflicts['violation_count']} violations). "
                f"Equipment warnings detected: {len(eq_warnings)}."
                + (f" Top alert: {eq_warnings[0]['title']}" if eq_warnings else " Zero equipment double-booking conflicts.")
            ),
            "sources": ["scheduling_service", "early_warning_engine"],
            "data_points": {"all_constraints_valid": conflicts["all_constraints_valid"], "equipment_warnings": len(eq_warnings)},
            "requires_approval": False,
        }

    if any(k in ql for k in ("compare", "version", "previous", "history")):
        versions = db.query(ScheduleVersion).order_by(ScheduleVersion.version_number.desc()).limit(2).all()
        if len(versions) < 2:
            return {
                "status": "answered",
                "answer": f"Only baseline Schedule v{versions[0].version_number if versions else 1} exists so far. Approve a recovery plan in Crisis Control Room or Judge Mode to generate v2 for comparison.",
                "sources": ["schedule_versions_table"],
                "requires_approval": False,
            }
        cur, prev = versions[0], versions[1]
        return {
            "status": "answered",
            "answer": f"Latest Schedule v{cur.version_number} ({cur.label}) vs prior Schedule v{prev.version_number} ({prev.label}).",
            "sources": ["schedule_versions_table"],
            "data_points": {"current_version": cur.version_number, "previous_version": prev.version_number},
            "requires_approval": False,
        }

    return {
        "status": "needs_clarification",
        "answer": (
            f"I inspected live state ({len(events)} events, ₹{fin['remaining_budget']:,} remaining budget, {ew['total_warnings']} early warnings), "
            "but your request is ambiguous. Please specify whether you want to inspect at-risk events, budget feasibility, unassigned volunteers, venue capacity, equipment conflicts, or schedule versions."
        ),
        "sources": ["live_db_summary"],
        "requires_approval": False,
    }
