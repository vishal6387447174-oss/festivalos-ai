"""
Tests for Crisis Recovery, Multiple Simultaneous Incidents, Completed-Event Immutability,
Approval Requirements, Held Notifications, Version Conflict Detection & Transaction Rollback.
"""
from __future__ import annotations

import pytest
from fastapi import HTTPException
from conftest import auth_headers
from database.session import SessionLocal
from models.entities import Event, Festival, RecoveryPlan, User
from services.approval_service import decide_recovery_plan_approval


def test_completed_event_cannot_be_mutated_via_api(client):
    org_hdr = auth_headers(client, "organizer")
    client.post("/api/judge/reset", headers=org_hdr)

    ev_list = client.get("/api/events", headers=org_hdr).json()["events"]
    completed_ev = next(e for e in ev_list if e["status"] == "Completed")
    resp = client.patch(
        f"/api/events/{completed_ev['id']}",
        json={"name": "Illegal Rename of Completed Event"},
        headers=org_hdr,
    )
    assert resp.status_code == 409
    assert "immutable" in resp.text.lower()


def test_multi_crisis_simultaneous_recovery_human_approval_and_transaction_rollback(client):
    org_hdr = auth_headers(client, "organizer")
    client.post("/api/judge/reset", headers=org_hdr)

    # Record baseline completed events before crisis
    before_events = client.get("/api/events", headers=org_hdr).json()["events"]
    before_completed = {
        e["code"]: (e["venue_id"], e["start_slot"], e["status"])
        for e in before_events
        if e["status"] == "Completed"
    }
    assert len(before_completed) == 5

    # Trigger 7 simultaneous disruptions (2 venue closures, sponsor withdrawal, budget cut, volunteer shortage, speaker cancel, delay)
    mc_resp = client.post("/api/judge/trigger-multi-crisis", headers=org_hdr)
    assert mc_resp.status_code == 200, mc_resp.text
    mc = mc_resp.json()
    assert len(mc["recovery_plans"]) >= 1
    assert all(p["all_constraints_valid"] is True for p in mc["recovery_plans"])

    # Verify external SMS notification is HELD pending human approval (never sent before approval!)
    notifs_before = client.get("/api/notifications", headers=org_hdr).json()
    assert any(n["delivery_status"] == "held_pending_approval" for n in notifs_before)

    # Verify live schedule version is STILL v1 before approval!
    exec_before = client.get("/api/dashboard/executive", headers=org_hdr).json()
    assert exec_before["festival"]["schedule_version"] == 1

    target_plan_id = mc["recovery_plans"][0]["id"]

    # Test Transaction Rollback when a mid-commit failure occurs: Schedule MUST stay at v1!
    db = SessionLocal()
    try:
        org_user = db.query(User).filter(User.role_name == "organizer").first()
        with pytest.raises(HTTPException) as exc_info:
            decide_recovery_plan_approval(
                db=db,
                plan_id=target_plan_id,
                decision="approve",
                current_user=org_user,
                simulate_failure_after_stage=True,
            )
        assert exc_info.value.status_code == 500
        fest_check = db.query(Festival).filter(Festival.id == 1).first()
        plan_check = db.query(RecoveryPlan).filter(RecoveryPlan.id == target_plan_id).first()
        assert fest_check.current_schedule_version == 1
        assert plan_check.status == "pending_approval"
    finally:
        db.close()

    # Test Optimistic Version Conflict rejection (client sends stale/wrong version 99)
    stale_resp = client.post(
        f"/api/crisis/plans/{target_plan_id}/decide",
        json={"decision": "approve", "expected_schedule_version": 99},
        headers=org_hdr,
    )
    assert stale_resp.status_code == 409

    # Now approve legitimately as Organizer with expected_schedule_version=1
    ok_resp = client.post(
        f"/api/crisis/plans/{target_plan_id}/decide",
        json={"decision": "approve", "expected_schedule_version": 1, "decision_notes": "Pytest verified approval"},
        headers=org_hdr,
    )
    assert ok_resp.status_code == 200, ok_resp.text
    assert ok_resp.json()["new_schedule_version"] == 2

    # Verify ALL 5 Completed events remained 100% unchanged after recovery!
    after_events = client.get("/api/events", headers=org_hdr).json()["events"]
    after_completed = {
        e["code"]: (e["venue_id"], e["start_slot"], e["status"])
        for e in after_events
        if e["code"] in before_completed
    }
    assert after_completed == before_completed

    # Verify held notifications were released only AFTER commit
    notifs_after = client.get("/api/notifications", headers=org_hdr).json()
    assert not any(n["delivery_status"] == "held_pending_approval" for n in notifs_after)