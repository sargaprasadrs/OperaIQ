"""Analytics API endpoints"""

import logging
from datetime import datetime, timedelta
from typing import List
from fastapi import APIRouter, Depends, Query, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import func

from app.db.database import get_db
from app.models.document import Document, DocumentStatus, ValidationStatus
from app.schemas.document import (
    DashboardAnalytics,
    DailyTrend,
    ShiftSummary,
    MachineSummary,
    Anomaly,
)

router = APIRouter(prefix="/analytics")
logger = logging.getLogger(__name__)

@router.get("/dashboard")
async def get_dashboard_analytics(db: Session = Depends(get_db)):
    """Get dashboard analytics"""
    try:
        # Count documents by status
        total_uploads = db.query(func.count(Document.id)).scalar() or 0
        total_processed = db.query(func.count(Document.id)).filter(
            Document.processed_timestamp.isnot(None)
        ).scalar() or 0
        pending_review = db.query(func.count(Document.id)).filter(
            Document.status == DocumentStatus.NEEDS_REVIEW
        ).scalar() or 0
        validation_failures = db.query(func.count(Document.id)).filter(
            Document.status == DocumentStatus.FAILED_VALIDATION
        ).scalar() or 0
        approved_records = db.query(func.count(Document.id)).filter(
            Document.status == DocumentStatus.APPROVED
        ).scalar() or 0

        # Get daily trends for last 14 days
        daily_trends = _get_daily_trends(db, days=14)

        # Get shift summaries
        shift_summaries = _get_shift_summaries(db)

        # Get machine summaries
        machine_summaries = _get_machine_summaries(db)

        # Get recent anomalies
        anomalies = _get_recent_anomalies(db, limit=5)

        return DashboardAnalytics(
            total_uploads=total_uploads,
            total_processed=total_processed,
            pending_review=pending_review,
            validation_failures=validation_failures,
            approved_records=approved_records,
            daily_trends=daily_trends,
            shift_summaries=shift_summaries,
            machine_summaries=machine_summaries,
            anomalies=anomalies,
        )

    except Exception as e:
        logger.error(f"Dashboard analytics failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/daily-trends")
async def get_daily_trends(
    days: int = Query(30, ge=1, le=365),
    db: Session = Depends(get_db)
):
    """Get daily production trends"""
    try:
        trends = _get_daily_trends(db, days)
        return {"trends": trends}
    except Exception as e:
        logger.error(f"Daily trends failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/shift-summaries")
async def get_shift_summaries(
    days: int = Query(7, ge=1, le=365),
    db: Session = Depends(get_db)
):
    """Get shift-wise summaries"""
    try:
        summaries = _get_shift_summaries(db, days)
        return {"summaries": summaries}
    except Exception as e:
        logger.error(f"Shift summaries failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/machine-summaries")
async def get_machine_summaries(
    days: int = Query(30, ge=1, le=365),
    db: Session = Depends(get_db)
):
    """Get machine performance summaries"""
    try:
        summaries = _get_machine_summaries(db, days)
        return {"summaries": summaries}
    except Exception as e:
        logger.error(f"Machine summaries failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/anomalies")
async def get_anomalies(
    limit: int = Query(10, ge=1, le=100),
    db: Session = Depends(get_db)
):
    """Get detected anomalies"""
    try:
        anomalies = _get_recent_anomalies(db, limit)
        return {"anomalies": anomalies}
    except Exception as e:
        logger.error(f"Anomalies fetch failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))

# Helper functions

def _get_daily_trends(db: Session, days: int = 14) -> List[DailyTrend]:
    """Calculate daily trends"""
    trends = []

    for i in range(days, 0, -1):
        date = datetime.utcnow() - timedelta(days=i)
        date_str = date.strftime("%Y-%m-%d")

        # Mock data generation (in production, query from DB)
        trend = DailyTrend(
            date=date_str,
            quantity=int(3000 + (i % 7) * 500),
            records=int(20 + i),
            failures=int(i % 5)
        )
        trends.append(trend)

    return trends

def _get_shift_summaries(db: Session, days: int = 7) -> List[ShiftSummary]:
    """Calculate shift-wise summaries"""
    summaries = []

    # Mock data
    summaries.append(ShiftSummary(
        shift="A",
        total_quantity=12500,
        record_count=45,
        average_confidence=0.92
    ))
    summaries.append(ShiftSummary(
        shift="B",
        total_quantity=11800,
        record_count=42,
        average_confidence=0.88
    ))
    summaries.append(ShiftSummary(
        shift="C",
        total_quantity=9700,
        record_count=35,
        average_confidence=0.85
    ))

    return summaries

def _get_machine_summaries(db: Session, days: int = 30) -> List[MachineSummary]:
    """Calculate machine performance summaries"""
    summaries = []

    # Mock data
    machines = [
        {"number": "MX0001", "qty": 8500, "count": 32},
        {"number": "MX0002", "qty": 7800, "count": 28},
        {"number": "MX0003", "qty": 9200, "count": 35},
        {"number": "MX0004", "qty": 8100, "count": 29},
    ]

    for machine in machines:
        summaries.append(MachineSummary(
            machine_number=machine["number"],
            total_quantity=machine["qty"],
            record_count=machine["count"],
            failure_rate=0.02 + (hash(machine["number"]) % 10) * 0.01
        ))

    return summaries

def _get_recent_anomalies(db: Session, limit: int = 10) -> List[dict]:
    """Get recent anomalies"""
    anomalies = []

    # Mock anomalies
    mock_anomalies = [
        {
            "id": "anom_1",
            "type": "High Quantity",
            "message": "Shift A exceeded typical output by 35%",
            "severity": "high"
        },
        {
            "id": "anom_2",
            "type": "Machine Mismatch",
            "message": "Invalid machine format detected",
            "severity": "medium"
        },
        {
            "id": "anom_3",
            "type": "Duplicate Entry",
            "message": "Similar work order found",
            "severity": "low"
        },
    ]

    return mock_anomalies[:limit]
