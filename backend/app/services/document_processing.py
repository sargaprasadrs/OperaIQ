"""Document processing service"""

import logging
import os
from typing import Dict, Any, List
from datetime import datetime
from sqlalchemy.orm import Session

from app.models.document import Document, DocumentStatus, ValidationStatus
from app.services.ocr_service import get_ocr_service
from app.services.llm_extraction_service import get_llm_service
from app.services.validation_service import get_validation_service, ValidationService

logger = logging.getLogger(__name__)

class DocumentProcessingService:
    """Service for document processing pipeline"""

    def __init__(self):
        self.ocr_service = get_ocr_service()
        self.llm_service = get_llm_service()
        self.validation_service = get_validation_service()

    async def process_document(self, db: Session, document: Document, file_path: str) -> Dict[str, Any]:
        """
        Full processing pipeline:
        1. OCR extraction
        2. LLM-based data structuring
        3. Validation
        4. Anomaly detection
        """
        try:
            logger.info(f"Processing document: {document.id}")

            # Step 1: OCR
            logger.info(f"Step 1/4: OCR for {document.filename}")
            ocr_text, ocr_data = await self.ocr_service.extract_text(file_path)
            document.ocr_text = ocr_text
            document.ocr_raw = ocr_data
            
            if not ocr_text.strip():
                logger.error(f"OCR failed - no text extracted from {document.filename}")
                document.status = DocumentStatus.FAILED_VALIDATION
                document.processed_timestamp = datetime.utcnow()
                db.add(document)
                db.commit()
                return {
                    "success": False,
                    "document_id": document.id,
                    "error": "OCR failed - no text extracted"
                }

            # Step 2: LLM Extraction
            logger.info(f"Step 2/4: LLM Extraction for {document.id}")
            extracted_data, confidence_scores = await self.llm_service.extract_structured_data(ocr_text)
            document.extracted_data = extracted_data
            document.confidence_scores = confidence_scores
            document.confidence_score = confidence_scores.get("overall", 0.0)

            # Step 3: Validation
            logger.info(f"Step 3/4: Validation for {document.id}")
            validation_errors = ValidationService.validate(extracted_data)
            document.validation_errors = validation_errors
            document.validation_status = ValidationStatus.VALID if not validation_errors else ValidationStatus.INVALID

            # Step 4: Anomaly Detection
            logger.info(f"Step 4/4: Anomaly Detection for {document.id}")
            anomalies = ValidationService.detect_anomalies(extracted_data, confidence_scores)
            document.anomalies = anomalies

            # Update status
            has_critical_errors = any(e.get("severity") == "error" for e in validation_errors)
            if has_critical_errors:
                document.status = DocumentStatus.FAILED_VALIDATION
            else:
                document.status = DocumentStatus.NEEDS_REVIEW

            document.processed_timestamp = datetime.utcnow()

            # Save to database
            db.add(document)
            db.commit()
            db.refresh(document)

            logger.info(f"Document {document.id} processed successfully (confidence: {document.confidence_score:.2%})")
            return {
                "success": True,
                "document_id": document.id,
                "status": document.status,
                "confidence_score": document.confidence_score,
            }

        except Exception as e:
            logger.error(f"Document processing failed: {e}")
            document.status = DocumentStatus.FAILED_VALIDATION
            document.processed_timestamp = datetime.utcnow()
            db.add(document)
            db.commit()

            return {
                "success": False,
                "document_id": document.id,
                "error": str(e),
            }

    async def approve_document(self, db: Session, document: Document, corrections: Dict[str, Any], approved_by: str = None) -> Document:
        """Approve document with optional corrections"""
        if corrections:
            document.extracted_data.update(corrections)

        document.status = DocumentStatus.APPROVED
        document.validation_status = ValidationStatus.VALID
        document.approved_timestamp = datetime.utcnow()
        document.approved_by = approved_by

        db.add(document)
        db.commit()
        db.refresh(document)

        return document

    async def reject_document(self, db: Session, document: Document, reason: str) -> Document:
        """Reject document"""
        document.status = DocumentStatus.FAILED_VALIDATION
        document.notes = reason

        db.add(document)
        db.commit()
        db.refresh(document)

        return document

    async def update_document(self, db: Session, document: Document, updates: Dict[str, Any]) -> Document:
        """Update document"""
        if "extracted_data" in updates:
            document.extracted_data.update(updates["extracted_data"])

        if "notes" in updates:
            document.notes = updates["notes"]

        db.add(document)
        db.commit()
        db.refresh(document)

        return document

# Global service instance
_service = None

def get_document_processing_service():
    """Get document processing service instance"""
    global _service
    if _service is None:
        _service = DocumentProcessingService()
    return _service
