
from sqlalchemy import Column, Integer, String, Float, Text, DateTime
from datetime import datetime

from backend.app.core.database import Base


class Incident(Base):

    __tablename__ = "incidents"

    id = Column(Integer, primary_key=True, index=True)

    candidate_id = Column(String(50), unique=True, index=True, nullable=False)

    window_start = Column(DateTime, nullable=True)

    component = Column(String(255), nullable=True)

    vm_id = Column(String(100), nullable=True)

    cluster_key = Column(Text, nullable=True)

    cluster_id = Column(Integer, nullable=True)

    log_count = Column(Integer, default=0)

    warning_count = Column(Integer, default=0)

    error_count = Column(Integer, default=0)

    critical_count = Column(Integer, default=0)

    unique_templates = Column(Integer, default=0)

    sample_template = Column(Text, nullable=True)

    sample_message = Column(Text, nullable=True)

    anomaly_prediction = Column(Integer, nullable=True)

    anomaly_score = Column(Float, nullable=True)

    decision_score = Column(Float, nullable=True)

    isolation_forest_flag = Column(Integer, default=0)

    evidence = Column(Text, nullable=True)

    priority = Column(String(20), index=True, nullable=False)

    candidate_status = Column(String(50), nullable=True)

    created_at = Column(
        DateTime,
        default=datetime.utcnow,
        nullable=False
    )
