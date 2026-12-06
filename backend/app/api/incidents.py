
from functools import lru_cache
from pathlib import Path

import pandas as pd

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from backend.app.core.database import get_db
from backend.app.models.incident import Incident
from backend.app.services.rag_service import RAGService


router = APIRouter()

PROJECT_ROOT = Path(__file__).resolve().parents[3]

DATA_DIR = PROJECT_ROOT / "data" / "processed" / "openstack"
FINDINGS_FILE = DATA_DIR / "openstack_root_cause_findings.csv"


# --------------------------------------------------
# Data loaders
# --------------------------------------------------

@lru_cache(maxsize=1)
def load_findings():
    if not FINDINGS_FILE.exists():
        raise FileNotFoundError("RCA findings dataset not found")

    return pd.read_csv(FINDINGS_FILE)


@lru_cache(maxsize=1)
def get_rag_service():
    return RAGService()


def clean_record(record: dict) -> dict:
    """Convert missing pandas values to JSON-compatible values."""
    return {
        key: None if pd.isna(value) else value
        for key, value in record.items()
    }


def serialize_incident(incident: Incident) -> dict:
    """Convert a SQLAlchemy incident object into an API response."""
    excluded_fields = {"id", "created_at"}

    return {
        column.name: getattr(incident, column.name)
        for column in Incident.__table__.columns
        if column.name not in excluded_fields
    }


# --------------------------------------------------
# 1. List investigation candidates from SQLite
# --------------------------------------------------

@router.get("/")
def list_incidents(
    limit: int = Query(default=50, ge=1, le=200),
    offset: int = Query(default=0, ge=0),
    priority: str | None = Query(default=None),
    db: Session = Depends(get_db),
):
    query = db.query(Incident)

    if priority:
        query = query.filter(
            Incident.priority == priority.upper()
        )

    total = query.count()

    records = (
        query
        .order_by(Incident.id.asc())
        .offset(offset)
        .limit(limit)
        .all()
    )

    incidents = [
        serialize_incident(record)
        for record in records
    ]

    return {
        "success": True,
        "message": "Investigation candidates retrieved successfully",
        "data": {
            "total": total,
            "returned": len(incidents),
            "limit": limit,
            "offset": offset,
            "incidents": incidents,
        },
    }


# --------------------------------------------------
# 2. Retrieve an individual candidate from SQLite
# --------------------------------------------------

@router.get("/{candidate_id}")
def get_incident(
    candidate_id: str,
    db: Session = Depends(get_db),
):
    incident = (
        db.query(Incident)
        .filter(Incident.candidate_id == candidate_id)
        .first()
    )

    if incident is None:
        raise HTTPException(
            status_code=404,
            detail="Investigation candidate not found",
        )

    record = serialize_incident(incident)

    return {
        "success": True,
        "message": "Investigation candidate retrieved successfully",
        "data": record,
    }


# --------------------------------------------------
# 3. Generate RCA and RAG report
# --------------------------------------------------

@router.get("/findings/{finding_id}/report")
def generate_incident_report(finding_id: str):

    try:
        df = load_findings()

        matched = df[
            df["finding_id"] == finding_id
        ]

        if matched.empty:
            raise HTTPException(
                status_code=404,
                detail="RCA finding not found",
            )

        finding = clean_record(
            matched.iloc[0].to_dict()
        )

        rag = get_rag_service()

        report = rag.generate_report(
            finding=finding,
            top_k=3,
        )

        return {
            "success": True,
            "message": "Incident investigation report generated",
            "data": report,
        }

    except FileNotFoundError as exc:
        raise HTTPException(
            status_code=503,
            detail=str(exc),
        ) from exc
