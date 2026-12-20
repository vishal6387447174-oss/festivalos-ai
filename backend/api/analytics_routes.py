"""
Analytics & Downloadable PDF / CSV Reports API Routes (Section 29).
"""
from __future__ import annotations

from fastapi import APIRouter, Depends, Query
from fastapi.responses import Response
from sqlalchemy.orm import Session

from auth.security import require_permission
from database.session import get_db
from models.entities import User
from services.report_service import (
    build_comprehensive_analytics,
    export_analytics_csv,
    export_analytics_pdf,
)

router = APIRouter(prefix="/api/analytics", tags=["Analytics & Reports"])


@router.get("/overview")
def analytics_overview(
    festival_id: int = 1,
    _user: User = Depends(require_permission("read:all")),
    db: Session = Depends(get_db),
):
    return build_comprehensive_analytics(db, festival_id)


@router.get("/export/csv")
def download_csv_report(
    report_type: str = Query(default="events", pattern="^(events|budget|venues)$"),
    festival_id: int = 1,
    _user: User = Depends(require_permission("read:all")),
    db: Session = Depends(get_db),
):
    csv_data = export_analytics_csv(db, report_type=report_type, festival_id=festival_id)
    return Response(
        content=csv_data,
        media_type="text/csv",
        headers={"Content-Disposition": f'attachment; filename="festivalos_{report_type}_report.csv"'},
    )


@router.get("/export/pdf")
def download_pdf_report(
    festival_id: int = 1,
    _user: User = Depends(require_permission("read:all")),
    db: Session = Depends(get_db),
):
    pdf_bytes = export_analytics_pdf(db, festival_id=festival_id)
    return Response(
        content=pdf_bytes,
        media_type="application/pdf",
        headers={"Content-Disposition": 'attachment; filename="festivalos_executive_report.pdf"'},
    )