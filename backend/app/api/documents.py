"""Document API endpoints"""

import logging
import os
import uuid
from typing import List, Optional
from fastapi import APIRouter, File, UploadFile, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from datetime import datetime

from app.db.database import get_db, init_db
from app.models.document import Document, DocumentStatus, ValidationStatus
from app.schemas.document import (
    DocumentResponse,
    DocumentCreateResponse,
    DocumentUpdateRequest,
    DocumentApproveRequest,
    DocumentRejectRequest,
    ReviewQueueResponse,
)
from app.services.document_processing import get_document_processing_service
from app.core.config import settings

router = APIRouter(prefix="/documents")
logger = logging.getLogger(__name__)

# Initialize DB on startup
try:
    init_db()
except Exception as e:
    logger.warning(f"DB initialization warning: {e}")

@router.post("/upload")
async def upload_document(
    file: UploadFile = File(...),
    db: Session = Depends(get_db)
):
    """Upload a single document"""
    try:
        # Validate file
        if not file.filename:
            raise HTTPException(status_code=400, detail="No filename provided")

        file_ext = os.path.splitext(file.filename)[1].lower()
        if file_ext not in settings.ALLOWED_FILE_TYPES:
            raise HTTPException(status_code=400, detail=f"File type {file_ext} not allowed")

        # Create document record
        doc_id = str(uuid.uuid4())
        safe_filename = f"{doc_id}_{file.filename}"
        file_path = os.path.join(settings.UPLOAD_DIR, safe_filename)

        # Save file
        os.makedirs(settings.UPLOAD_DIR, exist_ok=True)
        content = await file.read()
        with open(file_path, "wb") as f:
            f.write(content)

        # Create document in database
        document = Document(
            id=doc_id,
            filename=file.filename,
            file_path=file_path,
            status=DocumentStatus.PROCESSING,
            validation_status=ValidationStatus.PENDING,
        )
        db.add(document)
        db.commit()
        db.refresh(document)

        # Process document asynchronously (in production, use Celery/Queue)
        processing_service = get_document_processing_service()
        await processing_service.process_document(db, document, file_path)

        # Refresh to get updated data
        db.refresh(document)

        return DocumentCreateResponse.from_orm(document)

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Upload failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/batch-upload")
async def batch_upload(
    files: List[UploadFile] = File(...),
    db: Session = Depends(get_db)
):
    """Upload multiple documents"""
    results = []

    for file in files:
        try:
            # Reuse single upload logic
            if not file.filename:
                continue

            file_ext = os.path.splitext(file.filename)[1].lower()
            if file_ext not in settings.ALLOWED_FILE_TYPES:
                continue

            doc_id = str(uuid.uuid4())
            safe_filename = f"{doc_id}_{file.filename}"
            file_path = os.path.join(settings.UPLOAD_DIR, safe_filename)

            os.makedirs(settings.UPLOAD_DIR, exist_ok=True)
            content = await file.read()
            with open(file_path, "wb") as f:
                f.write(content)

            document = Document(
                id=doc_id,
                filename=file.filename,
                file_path=file_path,
                status=DocumentStatus.PROCESSING,
                validation_status=ValidationStatus.PENDING,
            )
            db.add(document)
            db.commit()
            db.refresh(document)

            # Process asynchronously
            processing_service = get_document_processing_service()
            await processing_service.process_document(db, document, file_path)
            db.refresh(document)

            results.append(DocumentCreateResponse.from_orm(document))

        except Exception as e:
            logger.error(f"File {file.filename} upload failed: {e}")
            continue

    return results

@router.get("/review-queue")
async def get_review_queue(
    page: int = Query(1, ge=1),
    limit: int = Query(20, ge=1, le=100),
    db: Session = Depends(get_db)
):
    """Get documents needing review"""
    try:
        # Get documents that need review, ordered by upload time (newest first)
        query = db.query(Document).filter(
            Document.status.in_([
                DocumentStatus.PROCESSING,
                DocumentStatus.NEEDS_REVIEW,
                DocumentStatus.FAILED_VALIDATION
            ])
        ).order_by(Document.upload_timestamp.desc())

        total = query.count()
        documents = query.offset((page - 1) * limit).limit(limit).all()

        return ReviewQueueResponse(
            documents=[DocumentResponse.from_orm(doc) for doc in documents],
            total=total,
            page=page,
            limit=limit,
        )

    except Exception as e:
        logger.error(f"Review queue fetch failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/{document_id}")
async def get_document(
    document_id: str,
    db: Session = Depends(get_db)
):
    """Get single document"""
    try:
        document = db.query(Document).filter(Document.id == document_id).first()

        if not document:
            raise HTTPException(status_code=404, detail="Document not found")

        return DocumentResponse.from_orm(document)

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Document fetch failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.put("/{document_id}")
async def update_document(
    document_id: str,
    request: DocumentUpdateRequest,
    db: Session = Depends(get_db)
):
    """Update document"""
    try:
        document = db.query(Document).filter(Document.id == document_id).first()

        if not document:
            raise HTTPException(status_code=404, detail="Document not found")

        if request.extracted_data:
            if not document.extracted_data:
                document.extracted_data = {}
            document.extracted_data.update(request.extracted_data.dict(exclude_none=True))

        if request.notes:
            document.notes = request.notes

        db.add(document)
        db.commit()
        db.refresh(document)

        return DocumentResponse.from_orm(document)

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Document update failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/{document_id}/approve")
async def approve_document(
    document_id: str,
    request: DocumentApproveRequest,
    db: Session = Depends(get_db)
):
    """Approve document"""
    try:
        document = db.query(Document).filter(Document.id == document_id).first()

        if not document:
            raise HTTPException(status_code=404, detail="Document not found")

        processing_service = get_document_processing_service()
        corrections = request.extracted_data.dict(exclude_none=True) if request.extracted_data else {}

        document = await processing_service.approve_document(
            db,
            document,
            corrections,
            request.approved_by
        )

        return DocumentResponse.from_orm(document)

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Document approval failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/{document_id}/reject")
async def reject_document(
    document_id: str,
    request: DocumentRejectRequest,
    db: Session = Depends(get_db)
):
    """Reject document"""
    try:
        document = db.query(Document).filter(Document.id == document_id).first()

        if not document:
            raise HTTPException(status_code=404, detail="Document not found")

        processing_service = get_document_processing_service()
        document = await processing_service.reject_document(db, document, request.reason)

        return DocumentResponse.from_orm(document)

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Document rejection failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/{document_id}/history")
async def get_document_history(
    document_id: str,
    db: Session = Depends(get_db)
):
    """Get document processing history"""
    try:
        document = db.query(Document).filter(Document.id == document_id).first()

        if not document:
            raise HTTPException(status_code=404, detail="Document not found")

        return {
            "document_id": document_id,
            "filename": document.filename,
            "upload_timestamp": document.upload_timestamp,
            "processed_timestamp": document.processed_timestamp,
            "reviewed_timestamp": document.reviewed_timestamp,
            "approved_timestamp": document.approved_timestamp,
            "status_history": [
                {"status": document.status, "timestamp": document.processed_timestamp}
            ],
            "notes": document.notes,
        }

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"History fetch failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("")
async def search_documents(
    search_query: Optional[str] = None,
    shift: Optional[str] = None,
    machine: Optional[str] = None,
    status: Optional[str] = None,
    date_from: Optional[str] = None,
    date_to: Optional[str] = None,
    page: int = Query(1, ge=1),
    limit: int = Query(20, ge=1, le=100),
    db: Session = Depends(get_db)
):
    """Search documents"""
    try:
        query = db.query(Document)

        # Apply filters
        if search_query:
            search_term = f"%{search_query}%"
            query = query.filter(
                (Document.filename.ilike(search_term)) |
                (Document.notes.ilike(search_term))
            )

        if shift and shift in ['A', 'B', 'C']:
            # Filter by shift in extracted_data (would need JSON query in production)
            pass

        if machine:
            # Filter by machine in extracted_data
            pass

        if status:
            query = query.filter(Document.status == status)

        if date_from:
            query = query.filter(Document.upload_timestamp >= datetime.fromisoformat(date_from))

        if date_to:
            query = query.filter(Document.upload_timestamp <= datetime.fromisoformat(date_to))

        total = query.count()
        documents = query.order_by(Document.upload_timestamp.desc()).offset((page - 1) * limit).limit(limit).all()

        return ReviewQueueResponse(
            documents=[DocumentResponse.from_orm(doc) for doc in documents],
            total=total,
            page=page,
            limit=limit,
        )

    except Exception as e:
        logger.error(f"Search failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))
