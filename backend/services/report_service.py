"""
Analytics & Reporting Service (Section 29).
Generates live analytical datasets across all 11 operational domains and exports
genuine CSV and PDF (fpdf2) executive reports.
"""
from __future__ import annotations

import csv
from datetime import datetime, timezone
import io
from typing import Any, Dict, List
from fpdf import FPDF
from sqlalchemy.orm import Session

from models.entities import (
    Event,
    Festival,
    Incident,
    RecoveryPlan,
    Resource,
    Risk,
    Sponsor,
    TransportRoute,
    Venue,
    Volunteer,
    VolunteerShift,
)
from services.finance_service import compute_financial_summary


def build_comprehensive_analytics(db: Session, festival_id: int = 1) -> Dict[str, Any]:
    festival = db.query(Festival).filter(Festival.id == festival_id).first()
    events = db.query(Event).filter(Event.festival_id == festival_id).all()
    venues = db.query(Venue).filter(Venue.festival_id == festival_id).all()
    vols = db.query(Volunteer).filter(Volunteer.festival_id == festival_id).all()
    shifts = db.query(VolunteerShift).filter(VolunteerShift.festival_id == festival_id).all()
    resources = db.query(Resource).filter(Resource.festival_id == festival_id).all()
    incidents = db.query(Incident).filter(Incident.festival_id == festival_id).all()
    plans = db.query(RecoveryPlan).filter(RecoveryPlan.festival_id == festival_id).all()
    risks = db.query(Risk).filter(Risk.festival_id == festival_id).all()
    routes = db.query(TransportRoute).filter(TransportRoute.festival_id == festival_id).all()
    sponsors = db.query(Sponsor).filter(Sponsor.festival_id == festival_id).all()
    fin = compute_financial_summary(db, festival_id)

    status_counts: Dict[str, int] = {}
    cat_counts: Dict[str, int] = {}
    for e in events:
        status_counts[e.status] = status_counts.get(e.status, 0) + 1
        cat_counts[e.category] = cat_counts.get(e.category, 0) + 1

    shifts_per_vol: Dict[int, int] = {}
    for sh in shifts:
        shifts_per_vol[sh.volunteer_id] = shifts_per_vol.get(sh.volunteer_id, 0) + (sh.end_slot - sh.start_slot)

    venue_report = []
    for v in venues:
        ev_cnt = sum(1 for e in events if e.venue_id == v.id and e.status != "Cancelled")
        occ_pct = round((v.live_occupancy / float(max(1, v.capacity))) * 100.0, 1)
        venue_report.append({
            "code": v.code, "name": v.name, "zone": v.zone, "status": v.status,
            "capacity": v.capacity, "live_occupancy": v.live_occupancy,
            "occupancy_pct": occ_pct, "assigned_events": ev_cnt,
        })

    return {
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "festival_name": festival.name if festival else "AURA 2027",
        "schedule_version": festival.current_schedule_version if festival else 1,
        "festival_performance": {
            "total_events": len(events),
            "completed_events": status_counts.get("Completed", 0),
            "scheduled_or_active_events": status_counts.get("Scheduled", 0) + status_counts.get("Active", 0) + status_counts.get("Delayed", 0),
            "delayed_events": status_counts.get("Delayed", 0),
            "cancelled_events": status_counts.get("Cancelled", 0),
            "completion_preservation_rate_pct": round(
                ((len(events) - status_counts.get("Cancelled", 0)) / float(max(1, len(events)))) * 100.0, 1
            ),
        },
        "event_completion_by_status": [{"status": k, "count": v} for k, v in status_counts.items()],
        "event_distribution_by_category": [{"category": k, "count": v} for k, v in cat_counts.items()],
        "budget_utilization": fin,
        "volunteer_efficiency": {
            "total_volunteers": len(vols),
            "available_volunteers": sum(1 for w in vols if w.is_available),
            "active_shift_assignments": len(shifts),
            "avg_assigned_hours": round(
                (sum(shifts_per_vol.values()) * 0.5) / float(max(1, len(vols))), 1
            ),
        },
        "venue_utilization": venue_report,
        "equipment_usage": [
            {
                "code": r.code, "name": r.name, "category": r.category,
                "total": r.total_quantity, "available": r.available_quantity,
                "faulty": r.faulty_quantity, "condition_score": r.condition_score,
            }
            for r in resources
        ],
        "crowd_distribution": {
            "expected_total": festival.expected_attendees if festival else 5000,
            "checked_in_events_sum": sum(e.checked_in_count for e in events),
            "live_venue_dwell_sum": sum(v.live_occupancy for v in venues),
        },
        "crisis_recovery": {
            "total_incidents": len(incidents),
            "open_incidents": sum(1 for i in incidents if i.status in ("open", "mitigating")),
            "recovered_incidents": sum(1 for i in incidents if i.status in ("recovered", "resolved")),
            "recovery_plans_generated": len(plans),
            "recovery_plans_applied": sum(1 for p in plans if p.status == "applied"),
        },
        "risk_analysis": [
            {"code": r.risk_code, "category": r.category, "severity": r.severity, "title": r.title, "status": r.status}
            for r in risks
        ],
        "transportation": [
            {"code": t.route_code, "name": t.name, "type": t.route_type, "capacity": t.capacity, "load": t.current_load, "status": t.status}
            for t in routes
        ],
        "sponsor_contributions": [
            {"code": s.code, "name": s.name, "tier": s.tier, "amount": s.contribution_amount, "status": s.status}
            for s in sponsors
        ],
    }


def export_analytics_csv(db: Session, report_type: str = "events", festival_id: int = 1) -> str:
    buf = io.StringIO()
    writer = csv.writer(buf)
    data = build_comprehensive_analytics(db, festival_id)

    if report_type == "budget":
        writer.writerow(["Event Code", "Event Name", "Category", "Status", "Operational Cost (INR)", "Venue Cost (INR)", "Total Cost (INR)", "Bucket"])
        for row in data["budget_utilization"]["event_cost_breakdown"]:
            writer.writerow([
                row["event_code"], row["event_name"], row["category"], row["status"],
                row["event_operational_cost"], row["venue_cost"], row["total_cost"], row["accounting_bucket"],
            ])
    elif report_type == "venues":
        writer.writerow(["Venue Code", "Name", "Zone", "Status", "Capacity", "Live Occupancy", "Occupancy %", "Assigned Events"])
        for v in data["venue_utilization"]:
            writer.writerow([v["code"], v["name"], v["zone"], v["status"], v["capacity"], v["live_occupancy"], v["occupancy_pct"], v["assigned_events"]])
    else:
        events = db.query(Event).filter(Event.festival_id == festival_id).order_by(Event.id).all()
        venues = {v.id: v.name for v in db.query(Venue).filter(Venue.festival_id == festival_id).all()}
        writer.writerow(["Code", "Name", "Category", "Priority", "Status", "Venue", "Start Slot", "End Slot", "Expected Attendees", "Checked In", "Budget (INR)"])
        for e in events:
            writer.writerow([
                e.code, e.name, e.category, e.priority, e.status,
                venues.get(e.venue_id, "Unassigned"), e.start_slot, e.end_slot,
                e.expected_attendees, e.checked_in_count, e.budget_allocation,
            ])
    return buf.getvalue()



def _pdf_safe(text: str) -> str:
    return (
        str(text)
        .replace("\u2014", "-")
        .replace("\u2013", "-")
        .replace("\u20b9", "INR ")
        .replace("\u2022", "*")
        .encode("latin-1", "replace")
        .decode("latin-1")
    )

def export_analytics_pdf(db: Session, festival_id: int = 1) -> bytes:
    data = build_comprehensive_analytics(db, festival_id)
    fin = data["budget_utilization"]
    perf = data["festival_performance"]
    cr = data["crisis_recovery"]

    pdf = FPDF()
    pdf.set_auto_page_break(auto=True, margin=15)
    pdf.add_page()
    pdf.set_font("Helvetica", "B", 16)
    pdf.cell(0, 10, _pdf_safe(f"FESTIVALOS AI - Executive Operations Report ({data['festival_name']})"), new_x='LMARGIN', new_y='NEXT')
    pdf.set_font("Helvetica", "", 10)
    pdf.cell(0, 6, _pdf_safe(f"Schedule Version: v{data['schedule_version']} | Generated UTC: {data['generated_at']}"), new_x='LMARGIN', new_y='NEXT')
    pdf.ln(4)

    pdf.set_font("Helvetica", "B", 12)
    pdf.cell(0, 8, _pdf_safe("1. Festival & Schedule Performance"), new_x='LMARGIN', new_y='NEXT')
    pdf.set_font("Helvetica", "", 10)
    pdf.cell(0, 6, _pdf_safe(f"Total Events: {perf['total_events']} | Completed: {perf['completed_events']} | Active/Scheduled: {perf['scheduled_or_active_events']} | Delayed: {perf['delayed_events']} | Cancelled: {perf['cancelled_events']}"), new_x='LMARGIN', new_y='NEXT')
    pdf.cell(0, 6, _pdf_safe(f"Preservation Rate: {perf['completion_preservation_rate_pct']}%"), new_x='LMARGIN', new_y='NEXT')
    pdf.ln(3)

    pdf.set_font("Helvetica", "B", 12)
    pdf.cell(0, 8, _pdf_safe("2. Budget & Financial Intelligence"), new_x='LMARGIN', new_y='NEXT')
    pdf.set_font("Helvetica", "", 10)
    pdf.cell(0, 6, _pdf_safe(f"Effective Total Budget: INR {fin['total_budget']:,} | Active Sponsors: INR {fin['sponsor_contributions']:,} | Withdrawn: INR {fin['withdrawn_sponsor_amount']:,}"), new_x='LMARGIN', new_y='NEXT')
    pdf.cell(0, 6, _pdf_safe(f"Remaining Operational Ceiling: INR {fin['remaining_budget']:,} | Planned Upcoming Burn: INR {fin['planned_remaining_spend']:,} | Free Balance: INR {fin['free_unallocated_balance']:,}"), new_x='LMARGIN', new_y='NEXT')
    pdf.ln(3)

    pdf.set_font("Helvetica", "B", 12)
    pdf.cell(0, 8, _pdf_safe("3. Crisis Recovery & Workforce Status"), new_x='LMARGIN', new_y='NEXT')
    pdf.set_font("Helvetica", "", 10)
    pdf.cell(0, 6, _pdf_safe(f"Incidents Total: {cr['total_incidents']} (Open: {cr['open_incidents']}, Recovered: {cr['recovered_incidents']}) | Applied Recovery Plans: {cr['recovery_plans_applied']}"), new_x='LMARGIN', new_y='NEXT')
    ve = data["volunteer_efficiency"]
    pdf.cell(0, 6, _pdf_safe(f"Volunteers Available: {ve['available_volunteers']}/{ve['total_volunteers']} | Active Shifts: {ve['active_shift_assignments']} | Avg Workload: {ve['avg_assigned_hours']} hrs"), new_x='LMARGIN', new_y='NEXT')
    pdf.ln(3)

    pdf.set_font("Helvetica", "B", 12)
    pdf.cell(0, 8, _pdf_safe("4. Campus Venue Utilization Snapshot"), new_x='LMARGIN', new_y='NEXT')
    pdf.set_font("Helvetica", "", 9)
    for v in data["venue_utilization"]:
        pdf.cell(0, 5, _pdf_safe(f"{v['code']} - {v['name']} [{v['status'].upper()}]: Cap {v['capacity']}, Live Occ {v['live_occupancy']} ({v['occupancy_pct']}%), Events {v['assigned_events']}"), new_x='LMARGIN', new_y='NEXT')

    out = pdf.output()
    return bytes(out)
