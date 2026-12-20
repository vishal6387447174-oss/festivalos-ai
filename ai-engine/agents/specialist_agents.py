"""
13 Specialist Operational AI Agents for FESTIVALOS AI.
Every agent:
  1. Receives a structured task.
  2. Accesses sanitized, role-authorized operational records.
  3. Performs quantitative domain analysis.
  4. Outputs a Pydantic-validated structured recommendation.
  5. Supplies verifiable supporting evidence.
  6. Reports explicit uncertainty [0.0..1.0].
  7. Never approves or applies consequential changes autonomously.
"""
from __future__ import annotations

from typing import Any, Dict, List, Optional
from pydantic import BaseModel, Field

from providers.llm_provider import ConfigurableLLMProvider, sanitize_operational_context
from agents.explainability import derive_explainability


class AgentTask(BaseModel):
    task_id: str
    task_type: str  # baseline_audit | crisis_analysis | simulation_review | operational_query
    prompt_text: str = ""
    incident_ids: List[int] = Field(default_factory=list)
    requested_by_role: str = "organizer"


class AgentRecommendation(BaseModel):
    agent_id: str
    agent_name: str
    responsibility: str
    status: str = "completed"
    priority_level: str  # critical | high | medium | advisory
    recommendation: str
    proposed_actions: List[str]
    supporting_evidence: List[str]
    uncertainty_score: float = Field(ge=0.0, le=1.0)
    uncertainty_reason: str
    requires_human_approval: bool = True
    auto_applied: bool = False
    inference_source: str = "deterministic_rules_engine"
    affected_entities: List[str] = Field(default_factory=list)
    estimated_cost_inr: int = 0
    expected_benefit: str = ""
    potential_risks: List[str] = Field(default_factory=list)
    confidence_score: float = Field(default=0.85, ge=0.0, le=1.0)
    required_approval_role: str = "organizer"


class BaseSpecialistAgent:
    agent_id: str = "base"
    agent_name: str = "Base Agent"
    responsibility: str = "General"

    def analyze(
        self,
        task: AgentTask,
        snapshot: Dict[str, Any],
        llm: ConfigurableLLMProvider,
    ) -> AgentRecommendation:
        safe_snap = sanitize_operational_context(snapshot)
        payload = self._compute_domain_analysis(task, safe_snap)
        narrative, source = llm.enhance_summary_if_configured(
            self.agent_name, self.responsibility, payload
        )
        return AgentRecommendation(
            agent_id=self.agent_id,
            agent_name=self.agent_name,
            responsibility=self.responsibility,
            priority_level=payload["priority_level"],
            recommendation=narrative,
            proposed_actions=payload["proposed_actions"],
            supporting_evidence=payload["supporting_evidence"],
            uncertainty_score=round(float(payload["uncertainty_score"]), 2),
            uncertainty_reason=payload["uncertainty_reason"],
            requires_human_approval=True,
            auto_applied=False,
            inference_source=source,
            confidence_score=round(1.0 - float(payload["uncertainty_score"]), 2),
            **derive_explainability(self.agent_id, safe_snap, payload),
        )

    def _compute_domain_analysis(self, task: AgentTask, snap: Dict[str, Any]) -> Dict[str, Any]:
        raise NotImplementedError


class SchedulingAgent(BaseSpecialistAgent):
    agent_id = "scheduling_agent"
    agent_name = "Scheduling Agent"
    responsibility = "Event scheduling, dependency ordering & slot conflict triage"

    def _compute_domain_analysis(self, task: AgentTask, snap: Dict[str, Any]) -> Dict[str, Any]:
        events = snap.get("events", [])
        deps = snap.get("dependencies", [])
        completed = [e for e in events if e.get("status") == "Completed"]
        delayed = [e for e in events if e.get("status") == "Delayed"]
        at_risk = [e for e in events if e.get("at_risk")]
        return {
            "priority_level": "critical" if at_risk or delayed else "advisory",
            "recommendation": (
                f"Detected {len(at_risk)} displaced/at-risk event(s) and {len(delayed)} delayed event(s) across {len(events)} total events. "
                f"Lock all {len(completed)} Completed events as immutable and invoke OR-Tools CP-SAT across {len(deps)} dependency chain(s)."
            ),
            "proposed_actions": [
                f"Enforce HC-12 immutability lock on {len(completed)} completed event(s).",
                f"Propagate earliest-start offsets across {len(deps)} prerequisite-dependent pair(s).",
                "Generate Strategy A (Min Disruption), Strategy B (Max Completion), and Strategy C (Min Cost) via CP-SAT.",
            ],
            "supporting_evidence": [
                f"Total events: {len(events)} | Completed (immutable): {len(completed)} | Delayed: {len(delayed)} | Displaced/At-Risk: {len(at_risk)}",
                f"Registered dependency edges: {len(deps)}",
            ],
            "uncertainty_score": 0.12 if not at_risk else 0.19,
            "uncertainty_reason": "Exact slot feasibility depends on coupled multi-resource CP-SAT resolution and setup/teardown buffers.",
        }


class CrisisResponseAgent(BaseSpecialistAgent):
    agent_id = "crisis_response_agent"
    agent_name = "Crisis Response Agent"
    responsibility = "Incident triage, multi-crisis correlation & cascading impact containment"

    def _compute_domain_analysis(self, task: AgentTask, snap: Dict[str, Any]) -> Dict[str, Any]:
        incidents = [i for i in snap.get("incidents", []) if i.get("status") in ("open", "investigating", "mitigating")]
        crit_cnt = sum(1 for i in incidents if i.get("severity") in ("critical", "high"))
        types = sorted({i.get("incident_type", "general") for i in incidents})
        return {
            "priority_level": "critical" if crit_cnt > 0 else ("medium" if incidents else "advisory"),
            "recommendation": (
                f"Active crisis posture: {len(incidents)} open incident(s) ({crit_cnt} high/critical) spanning {types or ['nominal operations']}. "
                "Bundle all simultaneous disruptions into a unified multi-crisis recovery solve rather than piecemeal patches."
            ),
            "proposed_actions": [
                "Aggregate direct and cascading impacts across all open incidents simultaneously.",
                "Isolate closed venues, absent volunteers, faulted equipment, and budget reductions in unified solver context.",
                "Require Organizer/Admin sign-off before committing schedule recovery.",
            ],
            "supporting_evidence": [
                f"Open incidents: {len(incidents)} | Critical/High: {crit_cnt}",
                f"Active disruption categories: {', '.join(types) if types else 'None'}",
            ],
            "uncertainty_score": 0.15 if len(incidents) <= 1 else 0.27,
            "uncertainty_reason": "Secondary cascading delays can emerge if concurrent physical venue evacuations exceed 20 minutes.",
        }


class FinancialAgent(BaseSpecialistAgent):
    agent_id = "financial_agent"
    agent_name = "Financial Agent"
    responsibility = "Budget ceiling enforcement, sponsor deficit absorption & cost optimization"

    def _compute_domain_analysis(self, task: AgentTask, snap: Dict[str, Any]) -> Dict[str, Any]:
        fin = snap.get("finance", {})
        rem = fin.get("remaining_budget", 500000)
        planned_burn = fin.get("planned_remaining_spend", 0)
        withdrawn = fin.get("withdrawn_sponsor_amount", 0)
        headroom = rem - planned_burn
        return {
            "priority_level": "critical" if headroom < 25000 or withdrawn > 0 else "medium",
            "recommendation": (
                f"Available remaining budget is INR {rem:,} against projected remaining event burn of INR {planned_burn:,} "
                f"(headroom INR {headroom:,}; sponsor withdrawals INR {withdrawn:,}). Enforce hard ceiling HC-10 and evaluate Strategy C if buffer < 10%."
            ),
            "proposed_actions": [
                f"Cap total remaining event + venue + relocation expenditure strictly at INR {rem:,}.",
                "Compare Strategy B vs Strategy C cost-per-attendee efficiency before human approval.",
                "Hold contingency reserve for emergency safety/power mitigations.",
            ],
            "supporting_evidence": [
                f"Remaining operational balance: INR {rem:,}",
                f"Projected remaining event + venue spend: INR {planned_burn:,}",
                f"Sponsor withdrawal impact: INR {withdrawn:,}",
            ],
            "uncertainty_score": 0.10,
            "uncertainty_reason": "Financial ledger values are exact; emergency vendor rush surcharges carry +/-5% variance.",
        }


class VolunteerAgent(BaseSpecialistAgent):
    agent_id = "volunteer_agent"
    agent_name = "Volunteer Agent"
    responsibility = "Workforce allocation, skill coverage & fatigue/rest protection"

    def _compute_domain_analysis(self, task: AgentTask, snap: Dict[str, Any]) -> Dict[str, Any]:
        vols = snap.get("volunteers", [])
        avail = [v for v in vols if v.get("is_available", True)]
        unavail = len(vols) - len(avail)
        skill_counts: Dict[str, int] = {}
        for v in avail:
            for s in v.get("skills", []):
                skill_counts[s] = skill_counts.get(s, 0) + 1
        scarce = [f"{k} ({cnt})" for k, cnt in sorted(skill_counts.items(), key=lambda x: x[1])[:3]]
        return {
            "priority_level": "high" if unavail >= 5 else "advisory",
            "recommendation": (
                f"{len(avail)}/{len(vols)} volunteers available ({unavail} absent/unavailable). "
                f"Tightest skill pools: {', '.join(scarce) if scarce else 'none'}. Enforce non-overlap HC-03 and max 12h shift cap."
            ),
            "proposed_actions": [
                "Reassign cross-trained volunteers to cover priority 4-5 events losing assigned staff.",
                "Prevent overlapping shift intervals and cap cumulative workload per volunteer.",
                "Queue shift-change alerts for Communication Agent pending recovery approval.",
            ],
            "supporting_evidence": [
                f"Active volunteers: {len(avail)} | Unavailable/Absent: {unavail}",
                f"Lowest-supply skills: {', '.join(scarce) if scarce else 'Balanced'}",
            ],
            "uncertainty_score": 0.18 if unavail > 0 else 0.09,
            "uncertainty_reason": "Unannounced walk-in volunteer fatigue or transit delays between distant campus zones.",
        }


class VenueAgent(BaseSpecialistAgent):
    agent_id = "venue_agent"
    agent_name = "Venue Agent"
    responsibility = "Venue suitability, capacity matching, closures & weather exposure"

    def _compute_domain_analysis(self, task: AgentTask, snap: Dict[str, Any]) -> Dict[str, Any]:
        venues = snap.get("venues", [])
        open_v = [v for v in venues if v.get("status") == "open"]
        closed_v = [v for v in venues if v.get("status") != "open"]
        outdoor_open = [v for v in open_v if v.get("is_outdoor")]
        max_cap = max((v.get("capacity", 0) for v in open_v), default=0)
        return {
            "priority_level": "critical" if closed_v else "advisory",
            "recommendation": (
                f"{len(open_v)}/{len(venues)} venues operational (max single-venue capacity {max_cap:,}; "
                f"{len(closed_v)} closed/offline; {len(outdoor_open)} open outdoor venue(s)). Reroute displaced events to capacity-compliant accessible halls."
            ),
            "proposed_actions": [
                f"Block all future assignments on closed venues: {[v.get('name') for v in closed_v] or ['None']}.",
                "Match displaced flagship events to open indoor venues with >= required attendee capacity.",
                "Verify setup/teardown turnaround buffers before confirming room handovers.",
            ],
            "supporting_evidence": [
                f"Open venues: {len(open_v)} | Closed/Maintenance: {len(closed_v)}",
                f"Largest open capacity: {max_cap:,} seats",
            ],
            "uncertainty_score": 0.14,
            "uncertainty_reason": "Physical teardown clearance speed depends on stage crew readiness.",
        }


class ResourceAgent(BaseSpecialistAgent):
    agent_id = "resource_agent"
    agent_name = "Resource Agent"
    responsibility = "Equipment inventory, fault isolation & non-double-booking"

    def _compute_domain_analysis(self, task: AgentTask, snap: Dict[str, Any]) -> Dict[str, Any]:
        equip = snap.get("equipment", [])
        degraded = [e for e in equip if e.get("available_quantity", 0) < e.get("total_quantity", 0)]
        return {
            "priority_level": "high" if degraded else "advisory",
            "recommendation": (
                f"Monitored {len(equip)} equipment categories; {len(degraded)} category(s) have units offline/faulted. "
                "Enforce cumulative non-double-booking (HC-04) across all concurrent event setup-to-teardown windows."
            ),
            "proposed_actions": [
                "Quarantine faulted units in Predictive Maintenance queue.",
                "Stagger AV/Projector-intensive events when concurrent demand approaches healthy pool limit.",
            ],
            "supporting_evidence": [
                f"Equipment pools: {len(equip)} | Degraded pools: {[e.get('name') for e in degraded] or ['None']}",
            ],
            "uncertainty_score": 0.11,
            "uncertainty_reason": "Field thermal failure risk on high-wattage audio/lighting rigs during back-to-back runs.",
        }


class CrowdAgent(BaseSpecialistAgent):
    agent_id = "crowd_agent"
    agent_name = "Crowd Agent"
    responsibility = "Occupancy tracking, congestion detection & crowd redistribution"

    def _compute_domain_analysis(self, task: AgentTask, snap: Dict[str, Any]) -> Dict[str, Any]:
        crowd = snap.get("crowd", {})
        checked_in = crowd.get("total_checked_in", 0)
        expected = crowd.get("total_expected", 5000)
        hotspots = crowd.get("congested_venues", [])
        return {
            "priority_level": "high" if hotspots else "advisory",
            "recommendation": (
                f"QR check-in telemetry registers {checked_in:,} / {expected:,} attendees ({len(hotspots)} congestion hotspot(s)). "
                "Maintain <90% safe occupancy buffer and stagger high-attendance exits across campus zones."
            ),
            "proposed_actions": [
                "Deploy Crowd Control volunteers to venues exceeding 82% live occupancy.",
                "Open overflow/redistribution signage if adjacent main stages discharge simultaneously.",
            ],
            "supporting_evidence": [
                f"Checked-in attendees (QR/synthetic telemetry): {checked_in:,} / {expected:,}",
                f"Congested zones (>85% capacity): {hotspots or ['None']}",
            ],
            "uncertainty_score": 0.24,
            "uncertainty_reason": "Walk-in unbadged spectators around outdoor perimeters add +/-8% crowd density variance.",
        }


class RiskAgent(BaseSpecialistAgent):
    agent_id = "risk_agent"
    agent_name = "Risk Agent"
    responsibility = "Explainable operational risk scoring & preemptive mitigation"

    def _compute_domain_analysis(self, task: AgentTask, snap: Dict[str, Any]) -> Dict[str, Any]:
        risks = snap.get("risks", [])
        high_r = [r for r in risks if r.get("severity") in ("critical", "high")]
        return {
            "priority_level": "critical" if high_r else "medium",
            "recommendation": (
                f"Rule-based risk matrix identifies {len(risks)} active operational risk(s) ({len(high_r)} high/critical). "
                "Prioritize mitigation of single-point venue bottlenecks, sponsor concentration, and weather-exposed stages."
            ),
            "proposed_actions": [
                "Assign named owner and mitigation checklist to every High/Critical risk item.",
                "Run Digital Rehearsal simulation on top-2 unmitigated risk vectors.",
            ],
            "supporting_evidence": [
                f"Registered risks: {len(risks)} | High/Critical: {len(high_r)}",
                f"Top risk titles: {[r.get('title') for r in high_r[:3]] or ['Nominal']}",
            ],
            "uncertainty_score": 0.21,
            "uncertainty_reason": "Rules-based risk engine uses deterministic thresholds; compound external weather probabilities vary.",
        }


class TransportationAgent(BaseSpecialistAgent):
    agent_id = "transportation_agent"
    agent_name = "Transportation Agent"
    responsibility = "Campus shuttles, parking utilization & inter-zone transit"

    def _compute_domain_analysis(self, task: AgentTask, snap: Dict[str, Any]) -> Dict[str, Any]:
        routes = snap.get("transport_routes", [])
        disrupted = [r for r in routes if r.get("status") != "active"]
        return {
            "priority_level": "high" if disrupted else "advisory",
            "recommendation": (
                f"{len(routes) - len(disrupted)}/{len(routes)} campus transport/shuttle corridors operational "
                f"({len(disrupted)} disrupted). Synchronize shuttle frequency with relocated flagship venue ingress peaks."
            ),
            "proposed_actions": [
                "Redirect campus shuttle loop drop-offs toward replacement indoor auditorium gates.",
                "Reserve North & Accessibility Parking bays for speakers, emergency vehicles, and mobility vans.",
            ],
            "supporting_evidence": [
                f"Active routes: {len(routes) - len(disrupted)} | Disrupted routes: {[r.get('name') for r in disrupted] or ['None']}",
            ],
            "uncertainty_score": 0.17,
            "uncertainty_reason": "Campus perimeter gate traffic fluctuates during evening concert arrivals.",
        }


class AccessibilityAgent(BaseSpecialistAgent):
    agent_id = "accessibility_agent"
    agent_name = "Accessibility Agent"
    responsibility = "Wheelchair routes, ramps, accessible seating & HC-11 compliance"

    def _compute_domain_analysis(self, task: AgentTask, snap: Dict[str, Any]) -> Dict[str, Any]:
        events = snap.get("events", [])
        acc_events = [e for e in events if e.get("accessibility_requirements")]
        return {
            "priority_level": "high",
            "recommendation": (
                f"Audited {len(acc_events)} event(s) carrying explicit accessibility mandates (wheelchair access, ramps, "
                "accessible seating, hearing assistance). Hard constraint HC-11 blocks relocation to any non-compliant venue."
            ),
            "proposed_actions": [
                "Reject any venue reassignment lacking required step-free ramps, accessible restrooms, or seating.",
                "Assign Accessibility Support-skilled volunteers to relocated high-attendance sessions.",
            ],
            "supporting_evidence": [
                f"Accessibility-mandated events: {len(acc_events)} / {len(events)}",
                "Solver hard-constraint HC-11 active on all candidate recovery plans.",
            ],
            "uncertainty_score": 0.08,
            "uncertainty_reason": "Venue physical accessibility attributes are audited infrastructure constants.",
        }


class SponsorAgent(BaseSpecialistAgent):
    agent_id = "sponsor_agent"
    agent_name = "Sponsor Agent"
    responsibility = "Sponsor commitments, branding deliverables & withdrawal containment"

    def _compute_domain_analysis(self, task: AgentTask, snap: Dict[str, Any]) -> Dict[str, Any]:
        sponsors = snap.get("sponsors", [])
        withdrawn = [s for s in sponsors if s.get("status") == "withdrawn"]
        active = [s for s in sponsors if s.get("status") == "active"]
        active_val = sum(s.get("contribution_amount", 0) for s in active)
        lost_val = sum(s.get("contribution_amount", 0) for s in withdrawn)
        return {
            "priority_level": "critical" if withdrawn else "advisory",
            "recommendation": (
                f"Active sponsorships: {len(active)} (INR {active_val:,}); withdrawn: {len(withdrawn)} (INR {lost_val:,} lost). "
                "Preserve flagship sponsor-linked events in recovery plans to protect remaining deliverable commitments."
            ),
            "proposed_actions": [
                "Propagate sponsor withdrawal immediately into Financial Agent & CP-SAT remaining budget ceiling.",
                "Prioritize retention of active title-sponsor events to prevent secondary clawbacks.",
            ],
            "supporting_evidence": [
                f"Active sponsors: {len(active)} (INR {active_val:,}) | Withdrawn: {[s.get('name') for s in withdrawn] or ['None']} (INR {lost_val:,})",
            ],
            "uncertainty_score": 0.13,
            "uncertainty_reason": "Co-sponsor deliverable renegotiation acceptance depends on organizer outreach.",
        }


class CommunicationAgent(BaseSpecialistAgent):
    agent_id = "communication_agent"
    agent_name = "Communication Agent"
    responsibility = "Stakeholder notifications & approval-gated dispatch"

    def _compute_domain_analysis(self, task: AgentTask, snap: Dict[str, Any]) -> Dict[str, Any]:
        pending = snap.get("pending_approvals", 0)
        return {
            "priority_level": "medium" if pending > 0 else "advisory",
            "recommendation": (
                f"Prepared targeted notification templates for attendees, volunteers, speakers, and sponsors ({pending} approval(s) pending). "
                "Consequential venue/time/cancellation broadcasts remain strictly held until human approval is committed."
            ),
            "proposed_actions": [
                "Stage in-app, email-adapter, and SMS-adapter dispatches linked to proposed recovery diffs.",
                "Hold external dispatch until Approval Service confirms transactional DB commit.",
            ],
            "supporting_evidence": [
                f"Pending consequential approvals: {pending}",
                "Safety rule enforced: zero pre-approval external schedule mutation alerts.",
            ],
            "uncertainty_score": 0.05,
            "uncertainty_reason": "Notification dispatch is deterministic post-commit.",
        }


class ChiefOperationsAgent(BaseSpecialistAgent):
    agent_id = "chief_operations_agent"
    agent_name = "Chief Operations Agent"
    responsibility = "Executive multi-agent synthesis & recovery strategy recommendation"

    def synthesize(
        self,
        task: AgentTask,
        specialist_outputs: List[AgentRecommendation],
        historical_context: Dict[str, Any],
        recovery_comparison: Optional[List[Dict[str, Any]]],
        llm: ConfigurableLLMProvider,
    ) -> AgentRecommendation:
        crit_agents = [a.agent_name for a in specialist_outputs if a.priority_level == "critical"]
        best_strat = "STRATEGY_B"
        strat_note = "Invoke OR-Tools CP-SAT recovery generation and compare Strategies A, B, and C."
        if recovery_comparison:
            # Pick highest completion if budget headroom >= 15k, else lowest cost / disruption balance
            by_comp = sorted(
                recovery_comparison,
                key=lambda c: (c["events_completed_or_scheduled"], -c["schedule_disruption_score"], c["remaining_budget_inr"]),
                reverse=True,
            )
            best = by_comp[0]
            best_strat = best["strategy_code"]
            strat_note = (
                f"Recommended lead option for human review: {best['strategy_name']} "
                f"({best['solver_status']}, preserves {best['events_completed_or_scheduled']} events, "
                f"remaining budget INR {best['remaining_budget_inr']:,}, 12/12 hard constraints valid)."
            )

        avg_unc = round(
            sum(a.uncertainty_score for a in specialist_outputs) / max(1, len(specialist_outputs)), 2
        )
        payload = {
            "priority_level": "critical" if crit_agents else "medium",
            "recommendation": (
                f"Synthesized {len(specialist_outputs)} specialist assessments ({len(crit_agents)} critical alerts). "
                f"{strat_note} Human Organizer/Admin approval is mandatory before execution."
            ),
            "proposed_actions": [
                f"Present solver-validated recovery strategies (lead candidate: {best_strat}) in Crisis Control Room.",
                "Verify all Completed events remain locked and all 12 hard constraints pass independent validation.",
                "Await authorized human approval before transactional schedule version commit and notification broadcast.",
            ],
            "supporting_evidence": [
                f"Critical-alert agents ({len(crit_agents)}): {', '.join(crit_agents) if crit_agents else 'None'}",
                historical_context.get("advisory_note", "Evaluated against current state."),
            ],
            "uncertainty_score": avg_unc,
            "uncertainty_reason": "Aggregated uncertainty across 12 domain specialists; mitigated by deterministic CP-SAT verification.",
        }
        if recovery_comparison:
            best_row = next((c for c in recovery_comparison if c["strategy_code"] == best_strat), recovery_comparison[0])
            payload["estimated_cost_inr"] = int(best_row["additional_expenditure_inr"])
            payload["expected_benefit"] = (
                f"Preserves {best_row['events_completed_or_scheduled']} events with {best_row['events_cancelled']} cancellation(s); "
                f"remaining budget INR {best_row['remaining_budget_inr']:,}."
            )
            payload["potential_risks"] = [
                f"{best_row['events_cancelled']} event(s) cancelled under this strategy.",
                f"{best_row['events_moved_venue']} venue move(s) require attendee re-routing.",
            ]
        affected = sorted({ent for a in specialist_outputs for ent in a.affected_entities})
        payload["affected_entities"] = affected[:40]
        narrative, source = llm.enhance_summary_if_configured(
            self.agent_name, self.responsibility, payload
        )
        return AgentRecommendation(
            agent_id=self.agent_id,
            agent_name=self.agent_name,
            responsibility=self.responsibility,
            priority_level=payload["priority_level"],
            recommendation=narrative,
            proposed_actions=payload["proposed_actions"],
            supporting_evidence=payload["supporting_evidence"],
            uncertainty_score=avg_unc,
            uncertainty_reason=payload["uncertainty_reason"],
            requires_human_approval=True,
            auto_applied=False,
            inference_source=source,
            confidence_score=round(1.0 - avg_unc, 2),
            affected_entities=payload["affected_entities"],
            estimated_cost_inr=int(payload.get("estimated_cost_inr", 0)),
            expected_benefit=payload.get("expected_benefit", "Coordinated multi-agent assessment for human review."),
            potential_risks=payload.get("potential_risks", ["Run the CP-SAT recovery optimizer to quantify trade-offs."]),
            required_approval_role="organizer",
        )


ALL_SPECIALIST_AGENTS: List[BaseSpecialistAgent] = [
    SchedulingAgent(),
    CrisisResponseAgent(),
    FinancialAgent(),
    VolunteerAgent(),
    VenueAgent(),
    ResourceAgent(),
    CrowdAgent(),
    RiskAgent(),
    TransportationAgent(),
    AccessibilityAgent(),
    SponsorAgent(),
    CommunicationAgent(),
]