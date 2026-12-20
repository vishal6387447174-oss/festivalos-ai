"""
Automated verification of all 12 P-006 Intelligent Digital Twin acceptance scenarios:
 1. Initial campus state & operational venue states
 2. Event-to-venue synchronization
 3. Venue closure visualization (temporarily_closed)
 4. Event relocation (proposed vs approved separation)
 5. Crowd redistribution & occupancy metrics
 6. Volunteer operations layer & reassignment
 7. Equipment operations layer & status visibility
 8. Budget updates (INR 5L -> INR 3.5L)
 9. Human approval workflow (commit to Schedule v2)
10. Historical playback (schedule_version=1 vs v2 + timeline)
11. WebSocket /ws/live connection & heartbeat
12. Clean scenario reset back to baseline v1
"""
from __future__ import annotations

from conftest import auth_headers


def test_p006_all_12_intelligent_digital_twin_scenarios(client):
    headers = auth_headers(client, "organizer")

    # 12 (pre-clean) & 1. Initial campus state & 2. Event-to-venue sync
    assert client.post("/api/judge/reset", headers=headers).status_code == 200
    tw0 = client.get("/api/digital-twin/state", headers=headers).json()
    assert len(tw0["venues"]) == 10
    assert sum(len(v["events"]) for v in tw0["venues"]) == 30
    assert all("operational_state" in v for v in tw0["venues"])
    assert tw0["volunteer_layer"]["total"] == 50
    assert len(tw0["equipment_layer"]) >= 1
    assert tw0["before_after_comparison"]["current_remaining_budget_inr"] == 500000

    # 3 & 8. Venue closure + Budget cut + Speaker cancellation
    assert client.post("/api/judge/step/reduce-budget", headers=headers).status_code == 200
    assert client.post("/api/judge/step/close-two-venues", headers=headers).status_code == 200
    assert client.post("/api/judge/step/cancel-speaker", headers=headers).status_code == 200

    tw_crisis = client.get("/api/digital-twin/state", headers=headers).json()
    closed = [v for v in tw_crisis["venues"] if v["operational_state"] == "temporarily_closed"]
    assert len(closed) >= 2
    assert tw_crisis["before_after_comparison"]["current_remaining_budget_inr"] == 350000

    # 4. Run recovery -> Proposed state strictly separated from approved event_movements + AI agent network populated
    r_rec = client.post("/api/judge/step/run-recovery", headers=headers)
    assert r_rec.status_code == 200
    plans = r_rec.json()["recovery_plans"]
    assert len(plans) >= 2

    tw_prop = client.get("/api/digital-twin/state", headers=headers).json()
    assert len(tw_prop["event_movements"]) == 0
    assert len(tw_prop["proposed_recovery_plans"]) >= 2
    assert len(tw_prop["ai_agent_network"]) == 13
    assert all(ag["status"] == "completed" for ag in tw_prop["ai_agent_network"])

    # 5, 6, 7, 9. Human approval commits v2 -> Twin reflects relocations, occupancy, volunteers & equipment
    chosen = plans[0]
    r_app = client.post(
        f"/api/crisis/plans/{chosen['id']}/decide",
        json={
            "decision": "approve",
            "decision_notes": "P-006 automated verification approval",
            "expected_schedule_version": chosen.get("base_schedule_version", 1),
        },
        headers=headers,
    )
    assert r_app.status_code == 200
    tw_v2 = client.get("/api/digital-twin/state", headers=headers).json()
    assert tw_v2["schedule_version"] >= 2
    assert len(tw_v2["event_movements"]) >= 1
    assert tw_v2["volunteer_layer"]["assigned"] >= 1
    assert len(tw_v2["equipment_layer"]) >= 1

    # 10. Historical playback: view v1 snapshot vs live v2 + authentic timeline
    tw_hist = client.get("/api/digital-twin/state?schedule_version=1", headers=headers).json()
    assert tw_hist["viewing_schedule_version"] == 1
    assert tw_hist["is_historical_time_travel"] is True
    assert len(tw_hist["available_versions"]) >= 2
    assert len(tw_hist["recovery_timeline"]) >= 3

    # 11. WebSocket /ws/live connection & ping/pong heartbeat
    with client.websocket_connect("/ws/live") as ws:
        hello = ws.receive_json()
        assert hello["event"] == "connected"
        ws.send_text("ping")
        pong = ws.receive_json()
        assert pong["event"] == "pong"

    # 12. Scenario reset restores clean baseline v1
    assert client.post("/api/judge/reset", headers=headers).status_code == 200
    tw_reset = client.get("/api/digital-twin/state", headers=headers).json()
    assert tw_reset["schedule_version"] == 1
    assert tw_reset["before_after_comparison"]["closed_venues"] == 0
    assert tw_reset["before_after_comparison"]["current_remaining_budget_inr"] == 500000
