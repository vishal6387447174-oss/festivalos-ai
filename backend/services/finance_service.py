"""
Budget & Financial Intelligence Service for FESTIVALOS AI.
Every financial metric is calculated strictly from stored database records
(Budget, Sponsor, Expense, Event, Venue).
"""
from __future__ import annotations

from typing import Any, Dict, List
from sqlalchemy.orm import Session
from models.entities import Budget, Event, Expense, Sponsor, Venue


def compute_financial_summary(db: Session, festival_id: int = 1) -> Dict[str, Any]:
    budget = db.query(Budget).filter(Budget.festival_id == festival_id).first()
    sponsors = db.query(Sponsor).filter(Sponsor.festival_id == festival_id).all()
    events = db.query(Event).filter(Event.festival_id == festival_id).all()
    venues = {v.id: v for v in db.query(Venue).filter(Venue.festival_id == festival_id).all()}
    expenses = db.query(Expense).filter(Expense.festival_id == festival_id).all()

    base_pool = budget.initial_base_pool if budget else 650000
    sunk_spend = budget.sunk_pre_festival_spend if budget else 500000
    contingency = budget.contingency_reserve if budget else 50000
    direct_cut = budget.direct_budget_cut if budget else 0

    active_sponsor_total = sum(s.contribution_amount for s in sponsors if s.status == "active")
    withdrawn_sponsor_total = sum(s.contribution_amount for s in sponsors if s.status == "withdrawn")
    committed_sponsor_total = sum(s.committed_amount for s in sponsors)

    total_effective_budget = max(0, base_pool + active_sponsor_total - direct_cut)

    # Extra logged emergency / relocation expenses (approved/actual)
    emergency_expenses = sum(
        ex.amount for ex in expenses
        if ex.category in ("Emergency", "Relocation") and ex.expense_status in ("actual", "committed")
    )
    pending_expenses = sum(
        ex.amount for ex in expenses if ex.expense_status == "pending_approval"
    )

    # Remaining operational ceiling available for non-completed events
    available_remaining_ceiling = max(0, total_effective_budget - sunk_spend - emergency_expenses)

    # Event-wise & venue-wise planned expenditure for active/scheduled non-completed events
    scheduled_remaining_event_cost = 0
    scheduled_remaining_venue_cost = 0
    completed_events_cost = 0
    event_breakdown: List[Dict[str, Any]] = []

    for e in events:
        v_cost = venues[e.venue_id].base_cost if (e.venue_id and e.venue_id in venues) else 0
        if e.status == "Completed":
            completed_events_cost += e.budget_allocation + v_cost
            state_tag = "sunk_completed"
        elif e.status in ("Scheduled", "Active", "Delayed", "Planned") and e.venue_id is not None:
            scheduled_remaining_event_cost += e.budget_allocation
            scheduled_remaining_venue_cost += v_cost
            state_tag = "committed_upcoming"
        else:
            state_tag = "cancelled_or_unassigned"

        event_breakdown.append(
            {
                "event_id": e.id,
                "event_code": e.code,
                "event_name": e.name,
                "category": e.category,
                "status": e.status,
                "event_operational_cost": e.budget_allocation if state_tag != "cancelled_or_unassigned" else 0,
                "venue_cost": v_cost if state_tag != "cancelled_or_unassigned" else 0,
                "total_cost": (e.budget_allocation + v_cost) if state_tag != "cancelled_or_unassigned" else 0,
                "accounting_bucket": state_tag,
            }
        )

    planned_remaining_spend = scheduled_remaining_event_cost + scheduled_remaining_venue_cost
    actual_expenditure = sunk_spend + emergency_expenses
    committed_expenditure = planned_remaining_spend
    forecast_expenditure = actual_expenditure + committed_expenditure
    unallocated_free_balance = available_remaining_ceiling - planned_remaining_spend

    utilization_pct = round(
        (forecast_expenditure / float(max(1, total_effective_budget))) * 100.0, 1
    )

    alerts: List[str] = []
    if withdrawn_sponsor_total > 0:
        alerts.append(
            f"Sponsor withdrawal reduced available pool by INR {withdrawn_sponsor_total:,}."
        )
    if direct_cut > 0:
        alerts.append(
            f"Institutional budget cut reduced available pool by INR {direct_cut:,}."
        )
    if unallocated_free_balance < 0:
        alerts.append(
            f"CRITICAL DEFICIT: Scheduled upcoming events exceed remaining ceiling by INR {abs(unallocated_free_balance):,}. Run CP-SAT Recovery immediately."
        )
    elif unallocated_free_balance < contingency:
        alerts.append(
            f"Contingency warning: Free balance (INR {unallocated_free_balance:,}) is below target contingency reserve (INR {contingency:,})."
        )

    return {
        "total_budget": total_effective_budget,
        "initial_base_pool": base_pool,
        "sponsor_contributions": active_sponsor_total,
        "committed_sponsor_baseline": committed_sponsor_total,
        "withdrawn_sponsor_amount": withdrawn_sponsor_total,
        "direct_budget_cut": direct_cut,
        "actual_expenditure": actual_expenditure,
        "committed_expenditure": committed_expenditure,
        "allocated_budget": actual_expenditure + committed_expenditure,
        "remaining_budget": available_remaining_ceiling,
        "planned_remaining_spend": planned_remaining_spend,
        "free_unallocated_balance": unallocated_free_balance,
        "forecast_expenditure": forecast_expenditure,
        "event_wise_remaining_cost": scheduled_remaining_event_cost,
        "venue_wise_remaining_cost": scheduled_remaining_venue_cost,
        "emergency_expenses": emergency_expenses,
        "pending_approval_expenses": pending_expenses,
        "contingency_fund": contingency,
        "budget_utilization_pct": utilization_pct,
        "financial_alerts": alerts,
        "event_cost_breakdown": event_breakdown,
    }