"""
Multi-Strategy Crisis Recovery Generator for FESTIVALOS AI.
Generates up to 3 genuinely solver-computed recovery alternatives via OR-Tools CP-SAT:
  - Strategy A: Minimum Disruption
  - Strategy B: Maximum Event Completion
  - Strategy C: Minimum Total Cost
Only returns plans that are solver-feasible and pass independent hard-constraint validation.
"""
from __future__ import annotations

from dataclasses import asdict
from typing import Any, Dict, List

from constraints.constraint_builder import OptimizationContext, OptimizationOutput
from scheduler.cpsat_scheduler import ObjectiveWeights, solve_festival_schedule


STRATEGY_A_WEIGHTS = ObjectiveWeights(
    strategy_code="STRATEGY_A",
    strategy_name="Strategy A — Minimum Disruption",
    base_completion_reward=52_000,
    priority_reward_unit=18_000,
    attendee_reward_unit=10,
    low_priority_scale_pct=85,
    venue_move_penalty=48_000,
    time_move_penalty=32_000,
    slot_shift_penalty=3_800,
    vol_reassign_penalty=2_200,
    spend_penalty_per_inr=1,
    extra_spend_penalty_per_inr=2,
    workload_max_slot_penalty=250,
)

STRATEGY_B_WEIGHTS = ObjectiveWeights(
    strategy_code="STRATEGY_B",
    strategy_name="Strategy B — Maximum Event Completion",
    base_completion_reward=260_000,
    priority_reward_unit=85_000,
    attendee_reward_unit=55,
    low_priority_scale_pct=100,
    venue_move_penalty=1_400,
    time_move_penalty=800,
    slot_shift_penalty=90,
    vol_reassign_penalty=100,
    spend_penalty_per_inr=1,
    extra_spend_penalty_per_inr=1,
    workload_max_slot_penalty=200,
)

STRATEGY_C_WEIGHTS = ObjectiveWeights(
    strategy_code="STRATEGY_C",
    strategy_name="Strategy C — Minimum Total Cost",
    base_completion_reward=38_000,
    priority_reward_unit=34_000,
    attendee_reward_unit=14,
    low_priority_scale_pct=22,   # Costly low-priority events yield if they burn scarce crisis budget
    venue_move_penalty=6_500,
    time_move_penalty=4_000,
    slot_shift_penalty=400,
    vol_reassign_penalty=300,
    spend_penalty_per_inr=4,
    extra_spend_penalty_per_inr=9,
    workload_max_slot_penalty=200,
)


def generate_recovery_alternatives(
    ctx: OptimizationContext,
    time_limit_per_strategy_sec: float = 3.5,
) -> Dict[str, Any]:
    strategies = [STRATEGY_A_WEIGHTS, STRATEGY_B_WEIGHTS, STRATEGY_C_WEIGHTS]
    valid_plans: List[OptimizationOutput] = []
    rejected_diagnostics: List[Dict[str, Any]] = []

    for w in strategies:
        out = solve_festival_schedule(ctx, weights=w, time_limit_seconds=time_limit_per_strategy_sec)
        if out.solver_status in ("OPTIMAL", "FEASIBLE") and out.all_constraints_valid:
            valid_plans.append(out)
        else:
            rejected_diagnostics.append(
                {
                    "strategy_code": w.strategy_code,
                    "strategy_name": w.strategy_name,
                    "solver_status": out.solver_status,
                    "all_constraints_valid": out.all_constraints_valid,
                    "infeasibility_reasons": out.infeasibility_reasons,
                }
            )

    comparison_table = []
    for p in valid_plans:
        delayed_count = sum(
            1 for a in p.allocations if a.scheduled and a.moved_time and a.shift_slots_delta > 0
        )
        disruption_index = (
            p.moved_venue_count * 10
            + p.moved_time_count * 6
            + p.volunteer_reassignments * 2
            + p.cancelled_count * 12
        )
        comparison_table.append(
            {
                "strategy_code": p.strategy_code,
                "strategy_name": p.strategy_name,
                "solver_status": p.solver_status,
                "is_proven_optimal": p.is_proven_optimal,
                "all_constraints_valid": p.all_constraints_valid,
                "runtime_ms": p.runtime_ms,
                "objective_value": p.objective_value,
                "events_completed_or_scheduled": p.scheduled_count,
                "completed_events_locked": p.completed_locked_count,
                "events_moved_venue": p.moved_venue_count,
                "events_delayed": delayed_count,
                "events_rescheduled_time": p.moved_time_count,
                "events_cancelled": p.cancelled_count,
                "total_expenditure_inr": p.total_spend,
                "additional_expenditure_inr": p.additional_recovery_spend,
                "remaining_budget_inr": p.remaining_budget,
                "venue_utilization_pct": p.venue_utilization_pct,
                "volunteer_reassignments": p.volunteer_reassignments,
                "equipment_changes": p.equipment_changes,
                "schedule_disruption_score": disruption_index,
            }
        )

    return {
        "plans": valid_plans,
        "comparison": comparison_table,
        "rejected_diagnostics": rejected_diagnostics,
    }