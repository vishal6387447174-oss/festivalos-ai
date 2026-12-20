"""
Comprehensive Verification Suite for the Focused College Festival Planner (100-Point Case Specification).
Covers:
  1. Starting plan scale & feasibility (5,000 attendees, 50 volunteers, 10 venues, 30 events, INR 5,00,000 remaining)
  2. Sequential updates in order (Speaker cancels -> Two venues close -> Sponsor withdraws) + Completed events fixed
  3. Exact Demo Case (30% budget drop to INR 3,50,000 + 200-person workshop room loss: 120-seat rejected, 220-seat selected, or cancelled if 220 unavailable)
  4. 100-Point Case Score rubric (30 / 20 / 20 / 20 / 10) + 0 credit for infeasible assignments + consistency invariants
  5. 3D Campus Graphic state sync & custom event input
"""
from fastapi.testclient import TestClient
from database.session import SessionLocal
from models.entities import Event, Venue
from services.evaluation_service import compute_case_score
from vercel_app import app


def test_starting_plan_scale_and_feasibility():
    with TestClient(app) as client:
        res = client.post("/api/planner/reset")
        assert res.status_code == 200, res.text
        data = res.json()

        fest = data["festival"]
        assert fest["attendees"] == 5000
        assert fest["volunteers_total"] == 50
        assert fest["venues_total"] == 10
        assert fest["events_total"] == 30
        assert fest["events_completed_fixed"] == 5
        assert fest["events_credited"] == 30

        fin = data["financials"]
        assert fin["available_budget_inr"] == 500000
        assert fin["total_spend_inr"] <= 500000
        assert fin["available_budget_inr"] - fin["total_spend_inr"] == fin["remaining_funds_inr"]

        assert "unassigned_volunteers" in data["workforce"]
        assert data["case_score"]["all_constraints_satisfied"] is True


def test_ordered_updates_keep_completed_fixed_and_return_required_outputs():
    with TestClient(app) as client:
        client.post("/api/planner/reset")
        baseline = client.get("/api/planner/state").json()
        completed_before = {
            r["event_id"]: (r["room_id"], r["start_slot"], r["status"])
            for r in baseline["schedule"]
            if r["status"] == "Completed"
        }
        assert len(completed_before) == 5

        # Attempt to mutate or delete a Completed event must be rejected with 409
        comp_db_id = next(r["id"] for r in baseline["schedule"] if r["status"] == "Completed")
        assert client.patch(f"/api/planner/events/{comp_db_id}", json={"name": "Illegal Edit"}).status_code == 409
        assert client.delete(f"/api/planner/events/{comp_db_id}").status_code == 409

        # Process the 3 mandatory updates strictly in order
        seq_res = client.post("/api/planner/updates/run-ordered-sequence")
        assert seq_res.status_code == 200, seq_res.text
        updates = seq_res.json()["updates_processed"]
        assert len(updates) == 3

        expected_types = ["speaker_cancellation", "venue_closures", "sponsor_withdrawal"]
        for idx, step in enumerate(updates):
            assert step["update_applied"]["type"] == expected_types[idx]
            assert step["solver"]["status"] in ("OPTIMAL", "FEASIBLE")
            assert step["solver"]["all_constraints_valid"] is True

            # Verify Required Output fields on every update
            assert len(step["schedule"]) == 30
            for row in step["schedule"]:
                for key in ("event_id", "slot", "room_id", "staffing", "status", "total_cost_inr", "requirements_met"):
                    assert key in row
            assert step["financials"]["total_spend_inr"] <= step["financials"]["available_budget_inr"]
            assert (
                step["financials"]["available_budget_inr"] - step["financials"]["total_spend_inr"]
                == step["financials"]["remaining_funds_inr"]
            )
            assert "unassigned_volunteers" in step["workforce"]
            assert isinstance(step["change_log"], list)

            # Completed events must remain 100% fixed after every update
            completed_after = {
                r["event_id"]: (r["room_id"], r["start_slot"], r["status"])
                for r in step["schedule"]
                if r["event_id"] in completed_before
            }
            assert completed_after == completed_before

        # Final update reduced budget by 30% to INR 3,50,000
        assert updates[-1]["financials"]["available_budget_inr"] == 350000


def test_exact_demo_case_200_workshop_120_vs_220_seats():
    with TestClient(app) as client:
        res = client.post("/api/planner/demo-case")
        assert res.status_code == 200, res.text
        demo_step = res.json()["demo_step"]

        # 1. Budget dropped 30% from 5,00,000 to 3,50,000
        assert demo_step["financials"]["available_budget_inr"] == 350000
        assert demo_step["financials"]["total_spend_inr"] <= 350000

        # 2. Workshop for 200 (EVT-016) lost VEN-08 (250 seats); 120-seat VEN-10 rejected; 220-seat VEN-09 selected
        ws = next(r for r in demo_step["schedule"] if r["event_id"] == "EVT-016")
        assert ws["attendees"] == 200
        assert ws["room_id"] != "VEN-10", "120-seat room can never serve 200 attendees"
        assert ws["room_id"] == "VEN-09"
        assert ws["room_capacity"] == 220
        assert ws["requirements_met"] is True
        assert ws["staffing"]["assigned_count"] >= ws["staffing"]["required_count"]

        spotlight = demo_step["workshop_spotlight"]
        assert spotlight["smaller_120_room"]["capacity"] == 120
        assert spotlight["smaller_120_room"]["verdict"] == "REJECTED_CAPACITY"
        assert spotlight["replacement_220_room"]["capacity"] == 220
        assert spotlight["replacement_220_room"]["verdict"] == "SELECTED"

        # 3. Fallback test: if 220-seat room & all >=200-seat rooms are ALSO closed, EVT-016 must cancel (never use 120-seat VEN-10)
        large_codes = ["VEN-01", "VEN-02", "VEN-03", "VEN-04", "VEN-05", "VEN-06", "VEN-07", "VEN-09"]
        close_all = client.post(
            "/api/planner/updates/apply",
            json={"update_type": "venue_closures", "parameters": {"venue_codes": large_codes}},
        )
        assert close_all.status_code == 200
        ws_after_all_closed = next(r for r in close_all.json()["step_output"]["schedule"] if r["event_id"] == "EVT-016")
        assert ws_after_all_closed["room_id"] is None
        assert ws_after_all_closed["status"] == "Cancelled"


def test_100_point_rubric_and_zero_credit_for_infeasible_assignment():
    with TestClient(app) as client:
        state = client.post("/api/planner/reset").json()
        score = state["case_score"]
        max_pts = [b["max"] for b in score["breakdown"]]
        assert max_pts == [30, 20, 20, 20, 10]
        assert sum(max_pts) == 100
        assert score["consistency_checks"]["schedule_equals_spend"] is True
        assert score["consistency_checks"]["budget_minus_spend_equals_remaining"] is True
        assert score["consistency_checks"]["change_log_matches_schedule_diffs"] is True

        # Force an illegal assignment in DB (200-person EVT-016 into 120-seat VEN-10) and verify 0 credit
        with SessionLocal() as db:
            ev16 = db.query(Event).filter(Event.code == "EVT-016").first()
            v10 = db.query(Venue).filter(Venue.code == "VEN-10").first()
            orig_vid = ev16.venue_id
            ev16.venue_id = v10.id
            db.commit()

            penalized = compute_case_score(db, festival_id=1)
            assert "EVT-016" in penalized["infeasible_assignments"]
            assert penalized["all_constraints_satisfied"] is False
            comp_pts_penalized = next(b["earned"] for b in penalized["breakdown"] if b["key"] == "completed_events")
            comp_pts_valid = next(b["earned"] for b in score["breakdown"] if b["key"] == "completed_events")
            assert comp_pts_penalized < comp_pts_valid

            ev16.venue_id = orig_vid
            db.commit()

        # Verify 3D Campus Graphic endpoint & Custom Event creation
        twin = client.get("/api/digital-twin/state")
        assert twin.status_code == 200
        assert len(twin.json()["venues"]) == 10

        add_res = client.post(
            "/api/planner/events",
            json={
                "code": "EVT-031",
                "name": "Embedded Systems Sprint",
                "category": "Tech",
                "priority": 3,
                "expected_attendees": 100,
                "budget_allocation": 6000,
                "required_volunteers": 2,
            },
        )
        assert add_res.status_code == 201, add_res.text
        client.post("/api/planner/reset")


def test_demo_case_all_three_branches_room_shift_and_cancel():
    with TestClient(app) as client:
        # Branch A: 220-seat VEN-09 free at original slot -> moves room, preserves slot
        res_a = client.post("/api/planner/demo-case?branch=room_220")
        assert res_a.status_code == 200, res_a.text
        ws_a = next(r for r in res_a.json()["demo_step"]["schedule"] if r["event_id"] == "EVT-016")
        assert ws_a["room_id"] == "VEN-09"
        assert ws_a["room_capacity"] == 220
        assert ws_a["moved_slot"] is False
        assert ws_a["requirements_met"] is True

        # Branch B: 220-seat VEN-09 busy at original slot -> shifts to a feasible conflict-free slot in VEN-09
        res_b = client.post("/api/planner/demo-case?branch=shift_slot")
        assert res_b.status_code == 200, res_b.text
        ws_b = next(r for r in res_b.json()["demo_step"]["schedule"] if r["event_id"] == "EVT-016")
        assert ws_b["room_id"] == "VEN-09"
        assert ws_b["room_capacity"] == 220
        assert ws_b["moved_slot"] is True
        assert ws_b["requirements_met"] is True

        # Branch C: 220-seat VEN-09 also unavailable (only 120-seat VEN-10 open among workshop rooms) -> cancels cleanly
        res_c = client.post("/api/planner/demo-case?branch=cancel")
        assert res_c.status_code == 200, res_c.text
        ws_c = next(r for r in res_c.json()["demo_step"]["schedule"] if r["event_id"] == "EVT-016")
        assert ws_c["room_id"] is None
        assert ws_c["status"] == "Cancelled"
        assert res_c.json()["demo_step"]["case_score"]["all_constraints_satisfied"] is True


def test_custom_dataset_json_export_import_and_all_updates_bundle():
    with TestClient(app) as client:
        client.post("/api/planner/reset")
        tpl = client.get("/api/planner/input-dataset")
        assert tpl.status_code == 200, tpl.text
        dataset = tpl.json()
        assert dataset["available_budget_inr"] == 500000
        assert len(dataset["venues"]) == 10
        assert len(dataset["volunteers"]) == 50
        assert len(dataset["events"]) == 30

        # Customize dataset & include an ordered update
        dataset["festival_name"] = "JUDGE TEST FEST 2027"
        dataset["updates"] = [
            {"update_type": "speaker_cancellation", "parameters": {"event_code": "EVT-014"}}
        ]
        imp = client.post("/api/planner/import", json=dataset)
        assert imp.status_code == 200, imp.text
        imp_data = imp.json()
        assert imp_data["imported_counts"]["events"] == 30
        assert imp_data["imported_counts"]["updates_executed"] == 1
        assert imp_data["state"]["festival"]["name"] == "JUDGE TEST FEST 2027"
        assert imp_data["state"]["case_score"]["all_constraints_satisfied"] is True

        # Verify Multi-Update Bundle Export returns v1 and v2
        bundle = client.get("/api/planner/export-all-updates")
        assert bundle.status_code == 200, bundle.text
        bdata = bundle.json()
        assert bdata["total_versions"] == 2
        assert len(bdata["updates_trace"]) == 2
        assert bdata["updates_trace"][1]["update_applied"]["type"] == "speaker_cancellation"

        client.post("/api/planner/reset")


def test_serverless_prior_updates_replay_and_staffing_change_log():
    with TestClient(app) as client:
        client.post("/api/planner/reset")

        # Simulate a client that already applied speaker_cancellation on Instance A,
        # then hits a fresh cold container (DB at v1) for Update 2 (venue_closures)
        res = client.post(
            "/api/planner/updates/apply",
            json={
                "update_type": "venue_closures",
                "parameters": {"venue_codes": ["VEN-04", "VEN-08"]},
                "prior_updates": [
                    {"update_type": "speaker_cancellation", "parameters": {"event_code": "EVT-014"}}
                ],
            },
        )
        assert res.status_code == 200, res.text
        state = res.json()["state"]
        # Replayed v2 (speaker_cancellation) + applied v3 (venue_closures)
        assert state["festival"]["schedule_version"] == 3
        assert len(state["applied_update_specs"]) == 2
        assert state["case_score"]["consistency_checks"]["change_log_matches_schedule_diffs"] is True

        # Volunteer absence should trigger staffing reassignments logged in change_log with 10/10 consistency
        vol_res = client.post(
            "/api/planner/updates/apply",
            json={
                "update_type": "volunteer_absence",
                "parameters": {"count": 8},
                "prior_updates": state["applied_update_specs"],
            },
        )
        assert vol_res.status_code == 200, vol_res.text
        v_step = vol_res.json()["step_output"]
        assert v_step["case_score"]["consistency_checks"]["change_log_matches_schedule_diffs"] is True
        client.post("/api/planner/reset")
