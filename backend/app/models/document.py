"""Database models for OperaiQ"""

from sqlalchemy import Column, String, Integer, Float, DateTime, Text, Boolean, Enum
from sqlalchemy.dialects.postgresql import JSON
from sqlalchemy.sql import func
from app.db.database import Base
from datetime import datetime
import enum as python_enum
import uuid

class DocumentStatus(str, python_enum.Enum):
    """Document processing status"""
    PROCESSING = "processing"
    NEEDS_REVIEW = "needs_review"
    APPROVED = "approved"
    FAILED_VALIDATION = "failed_validation"

class ValidationStatus(str, python_enum.Enum):
    """Validation status"""
    VALID = "valid"
    INVALID = "invalid"
    PENDING = "pending"

class Document(Base):
    """Document model"""
    __tablename__ = "documents"

    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    filename = Column(String, index=True)
    file_path = Column(String)
    
    # Status tracking
    status = Column(Enum(DocumentStatus), default=DocumentStatus.PROCESSING, index=True)
    validation_status = Column(Enum(ValidationStatus), default=ValidationStatus.PENDING, index=True)
    
    # Confidence scoring
    confidence_score = Column(Float, default=0.0)
    
    # Extracted data
    extracted_data = Column(JSON, nullable=True)
    confidence_scores = Column(JSON, nullable=True)
    
    # OCR output
    ocr_text = Column(Text, nullable=True)
    ocr_raw = Column(JSON, nullable=True)
    
    # Validation results
    validation_errors = Column(JSON, nullable=True)
    validation_warnings = Column(JSON, nullable=True)
    
    # AI Insights
    anomalies = Column(JSON, nullable=True)
    ai_insights = Column(Text, nullable=True)
    
    # Timestamps
    upload_timestamp = Column(DateTime, default=func.now(), index=True)
    processed_timestamp = Column(DateTime, nullable=True)
    reviewed_timestamp = Column(DateTime, nullable=True)
    approved_timestamp = Column(DateTime, nullable=True)
    
    # User tracking
    reviewed_by = Column(String, nullable=True)
    approved_by = Column(String, nullable=True)
    notes = Column(Text, nullable=True)

class ProcessingLog(Base):
    """Processing log for audit trail"""
    __tablename__ = "processing_logs"

    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    document_id = Column(String, index=True)
    
    step = Column(String)  # upload, ocr, extraction, validation, review, approval
    status = Column(String)
    message = Column(Text, nullable=True)
    
    duration_ms = Column(Integer, nullable=True)
    
    timestamp = Column(DateTime, default=func.now(), index=True)

class AnalyticsSnapshot(Base):
    """Daily analytics snapshot"""
    __tablename__ = "analytics_snapshots"

    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    
    snapshot_date = Column(DateTime, index=True)
    
    total_uploads = Column(Integer, default=0)
    total_processed = Column(Integer, default=0)
    total_approved = Column(Integer, default=0)
    total_failed = Column(Integer, default=0)
    
    shift_summaries = Column(JSON, nullable=True)
    machine_summaries = Column(JSON, nullable=True)
    daily_metrics = Column(JSON, nullable=True)
    
    created_at = Column(DateTime, default=func.now())
