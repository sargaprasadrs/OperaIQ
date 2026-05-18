"""Pydantic schemas for request/response validation"""

from pydantic import BaseModel, Field
from typing import Optional, Dict, Any, List
from datetime import datetime
from enum import Enum

class DocumentStatus(str, Enum):
    PROCESSING = "processing"
    NEEDS_REVIEW = "needs_review"
    APPROVED = "approved"
    FAILED_VALIDATION = "failed_validation"

class ValidationStatus(str, Enum):
    VALID = "valid"
    INVALID = "invalid"
    PENDING = "pending"

# Extracted Fields
class ExtractedFields(BaseModel):
    serial_number: Optional[int] = None
    date: Optional[str] = None
    shift: Optional[str] = None
    employee_number: Optional[str] = None
    operation_code: Optional[str] = None
    machine_number: Optional[str] = None
    work_order_number: Optional[str] = None
    quantity_produced: Optional[int] = None
    time_taken: Optional[float] = None

    class Config:
        json_schema_extra = {
            "example": {
                "serial_number": 1,
                "date": "20/04/26",
                "shift": "I",
                "employee_number": "BT4710",
                "operation_code": "856430",
                "machine_number": "MC-730",
                "work_order_number": "165460",
                "quantity_produced": 25,
                "time_taken": 4.0,
            }
        }

class ConfidenceScores(BaseModel):
    serial_number: float = Field(default=0.0, ge=0, le=1)
    date: float = Field(default=0.0, ge=0, le=1)
    shift: float = Field(default=0.0, ge=0, le=1)
    employee_number: float = Field(default=0.0, ge=0, le=1)
    operation_code: float = Field(default=0.0, ge=0, le=1)
    machine_number: float = Field(default=0.0, ge=0, le=1)
    work_order_number: float = Field(default=0.0, ge=0, le=1)
    quantity_produced: float = Field(default=0.0, ge=0, le=1)
    time_taken: float = Field(default=0.0, ge=0, le=1)
    overall: float = Field(default=0.0, ge=0, le=1)

class ValidationError(BaseModel):
    field: str
    message: str
    severity: str  # warning, error

class DocumentResponse(BaseModel):
    id: str
    filename: str
    status: DocumentStatus
    validation_status: ValidationStatus
    confidence_score: float
    extracted_data: ExtractedFields
    confidence_scores: ConfidenceScores
    ocr_text: Optional[str] = None
    validation_errors: Optional[List[ValidationError]] = None
    upload_timestamp: datetime
    processed_timestamp: Optional[datetime] = None

    class Config:
        from_attributes = True

class DocumentCreateResponse(BaseModel):
    id: str
    filename: str
    status: DocumentStatus
    upload_timestamp: datetime

    class Config:
        from_attributes = True

class DocumentUpdateRequest(BaseModel):
    extracted_data: Optional[ExtractedFields] = None
    notes: Optional[str] = None

class DocumentApproveRequest(BaseModel):
    extracted_data: Optional[ExtractedFields] = None
    approved_by: Optional[str] = None
    notes: Optional[str] = None

class DocumentRejectRequest(BaseModel):
    reason: str

# Analytics
class DailyTrend(BaseModel):
    date: str
    quantity: int
    records: int
    failures: int

class ShiftSummary(BaseModel):
    shift: str
    total_quantity: int
    record_count: int
    average_confidence: float

class MachineSummary(BaseModel):
    machine_number: str
    total_quantity: int
    record_count: int
    failure_rate: float

class Anomaly(BaseModel):
    id: str
    type: str
    message: str
    document_id: str
    severity: str

class DashboardAnalytics(BaseModel):
    total_uploads: int
    total_processed: int
    pending_review: int
    validation_failures: int
    approved_records: int
    daily_trends: List[DailyTrend]
    shift_summaries: List[ShiftSummary]
    machine_summaries: List[MachineSummary]
    anomalies: List[Anomaly]

class ReviewQueueResponse(BaseModel):
    documents: List[DocumentResponse]
    total: int
    page: int
    limit: int

class SearchFiltersSchema(BaseModel):
    search_query: Optional[str] = None
    shift: Optional[str] = None
    machine: Optional[str] = None
    status: Optional[str] = None
    date_from: Optional[str] = None
    date_to: Optional[str] = None
