# OperaiQ Architecture & Design

## System Overview

OperaiQ is a full-stack AI-powered operational intelligence platform for manufacturing. It combines OCR, AI extraction, validation, and analytics to process manufacturing operational documents into structured, actionable data.

```
┌─────────────────────────────────────────────────────────────┐
│                      Frontend (Next.js 15)                  │
│  ┌──────────────┬──────────────┬──────────────┐             │
│  │  Dashboard   │   Upload     │  Review      │  Search     │
│  │  Analytics   │  Interface   │  Queue       │  & History  │
│  └──────────────┴──────────────┴──────────────┘             │
└──────────────────────┬──────────────────────────┘            │
                       │ HTTP/REST API                         │
                       │                                       │
┌──────────────────────┴──────────────────────────┐            │
│              Backend (FastAPI)                   │            │
│  ┌────────────────────────────────────┐         │            │
│  │   API Routes & Controllers         │         │            │
│  │  - /documents                      │         │            │
│  │  - /analytics                      │         │            │
│  └────────────────────────────────────┘         │            │
│  ┌────────────────────────────────────┐         │            │
│  │   Business Logic Services          │         │            │
│  │  - OCR Service                     │         │            │
│  │  - AI Extraction Service           │         │            │
│  │  - Validation Service              │         │            │
│  │  - Document Processing Pipeline    │         │            │
│  └────────────────────────────────────┘         │            │
│  ┌────────────────────────────────────┐         │            │
│  │   Data Layer (SQLAlchemy ORM)      │         │            │
│  │  - Document Model                  │         │            │
│  │  - Processing Log Model            │         │            │
│  │  - Analytics Snapshot Model        │         │            │
│  └────────────────────────────────────┘         │            │
└──────────────────────┬───────────────────────────┘            │
       ┌──────────────┼──────────────┐                         │
       │              │              │                         │
    ┌──┴──┐      ┌────┴────┐    ┌──┴──────┐                   │
    │PaddleOCR/│  │ Gemini  │    │Database  │                  │
    │Tesseract │  │ API     │    │SQLite /  │                  │
    │OCR       │  │(AI)     │    │PostgreSQL│                  │
    └─────┘    └──────────┘    └──────────┘                   │
```

## Data Flow

### Document Processing Pipeline

```
1. UPLOAD
   User uploads document (PDF/Image)
   ↓
2. FILE STORAGE
   Document saved to uploads/ directory
   Database record created (status: PROCESSING)
   ↓
3. OCR EXTRACTION
   PaddleOCR/Tesseract extracts text from image/PDF
   Returns: raw_text + confidence scores
   ↓
4. AI STRUCTURING
   Gemini API processes OCR text
   Extracts structured fields (date, shift, machine, etc.)
   Returns: JSON structured data + field-level confidence
   ↓
5. VALIDATION
   ValidationService checks extracted data
   Runs validation rules:
   - Mandatory fields check
   - Format validation (dates, machine codes, etc.)
   - Duplicate detection
   - Range validation
   Returns: validation_errors, validation_status
   ↓
6. ANOMALY DETECTION
   Detects operational anomalies:
   - Unusual quantities
   - Low confidence extractions
   - Machine code mismatches
   - Duplicate work orders
   ↓
7. CONFIDENCE SCORING
   Overall confidence = average of field confidences
   Document status:
   - If critical errors: FAILED_VALIDATION
   - If warnings/low confidence: NEEDS_REVIEW
   - If clean: NEEDS_REVIEW (for all documents)
   ↓
8. STORAGE
   All extracted data, scores, errors stored in DB
   Document ready for human review
   ↓
9. HUMAN REVIEW
   User reviews document with visual indicators
   Can edit any field
   Can view AI insights and anomalies
   ↓
10. APPROVAL/REJECTION
    User approves (status: APPROVED)
    Data locked and stored for analytics
    Or rejects (status: FAILED_VALIDATION)
```

## Architecture Layers

### Frontend Architecture

```
Next.js 15 App Router
├── Pages (App Router)
│   ├── / (dashboard)
│   ├── /upload (document upload)
│   ├── /review (review queue)
│   ├── /review/[id] (document review)
│   └── /search (search & history)
├── Components
│   ├── /ui (base components)
│   │   ├── button, card, dialog, table, input, etc.
│   ├── /layout (main layout, sidebar)
│   ├── upload-zone (drag-drop upload)
│   └── dashboard-components (reusable dashboard widgets)
├── Services
│   └── api.ts (API client layer)
├── Types
│   └── index.ts (TypeScript interfaces)
├── Lib
│   ├── api-client.ts (axios instance)
│   └── validation.ts (client-side validation)
└── Hooks
    └── custom hooks
```

### Backend Architecture

```
FastAPI Application
├── main.py (entry point)
├── app/
│   ├── api/
│   │   ├── documents.py (document endpoints)
│   │   ├── analytics.py (analytics endpoints)
│   │   └── health.py (health checks)
│   ├── services/ (business logic)
│   │   ├── ocr_service.py (OCR processing)
│   │   ├── ai_extraction_service.py (AI extraction)
│   │   ├── validation_service.py (validation logic)
│   │   └── document_processing.py (orchestration)
│   ├── models/ (SQLAlchemy ORM)
│   │   └── document.py (Document, ProcessingLog, AnalyticsSnapshot)
│   ├── schemas/ (Pydantic schemas)
│   │   └── document.py (validation & serialization)
│   ├── db/ (database config)
│   │   └── database.py (SQLAlchemy setup)
│   └── core/ (configuration)
│       └── config.py (settings)
```

## Data Models

### Document Model
```sql
CREATE TABLE documents (
    id VARCHAR PRIMARY KEY,
    filename VARCHAR,
    file_path VARCHAR,
    status ENUM (processing, needs_review, approved, failed_validation),
    validation_status ENUM (valid, invalid, pending),
    confidence_score FLOAT,
    extracted_data JSON,
    confidence_scores JSON,
    ocr_text TEXT,
    ocr_raw JSON,
    validation_errors JSON,
    validation_warnings JSON,
    anomalies JSON,
    ai_insights TEXT,
    upload_timestamp DATETIME,
    processed_timestamp DATETIME,
    reviewed_timestamp DATETIME,
    approved_timestamp DATETIME,
    reviewed_by VARCHAR,
    approved_by VARCHAR,
    notes TEXT
)
```

### Extracted Fields
```json
{
    "date": "2024-01-15",
    "shift": "A",
    "employee_number": "EMP2451",
    "operation_code": "OP-0824",
    "machine_number": "MX0001",
    "work_order_number": "WO-2024-001847",
    "quantity_produced": 2450,
    "time_taken": 285
}
```

### Confidence Scores
```json
{
    "date": 0.95,
    "shift": 0.92,
    "employee_number": 0.88,
    "operation_code": 0.85,
    "machine_number": 0.91,
    "work_order_number": 0.89,
    "quantity_produced": 0.87,
    "time_taken": 0.80,
    "overall": 0.89
}
```

## Key Features Implementation

### 1. OCR Service
- **Location**: `app/services/ocr_service.py`
- **Engines**: PaddleOCR (default) or Tesseract
- **Input**: File path (image or PDF)
- **Output**: Extracted text + confidence metadata
- **Fallback**: Mock data for demo

### 2. AI Extraction Service
- **Location**: `app/services/ai_extraction_service.py`
- **Model**: Google Gemini API (configurable)
- **Input**: OCR text
- **Output**: Structured JSON + field-level confidence
- **Prompt**: Engineered to extract manufacturing fields
- **Fallback**: Mock extraction for demo

### 3. Validation Service
- **Location**: `app/services/validation_service.py`
- **Rules**:
  - Mandatory fields (date, shift, machine, quantity)
  - Format validation (dates, machine codes)
  - Range validation (quantities, time)
  - Anomaly detection
- **Output**: List of validation errors with severity levels

### 4. Document Processing Orchestration
- **Location**: `app/services/document_processing.py`
- **Pipeline**:
  1. OCR extraction
  2. AI structuring
  3. Validation
  4. Anomaly detection
  5. Status determination
  6. Database persistence

### 5. Confidence Scoring Algorithm
- OCR confidence + field extraction confidence
- Average of all field confidences
- Ranges: 0.0 (lowest) to 1.0 (highest)
- Threshold: 0.6 (60%) for recommended review

## API Endpoints

### Documents

```
POST   /api/documents/upload              Upload single document
POST   /api/documents/batch-upload        Upload multiple documents
GET    /api/documents/review-queue        Get documents needing review
GET    /api/documents/{id}                Get document details
PUT    /api/documents/{id}                Update document
POST   /api/documents/{id}/approve        Approve document
POST   /api/documents/{id}/reject         Reject document
GET    /api/documents/{id}/history        Get document audit trail
GET    /api/documents                     Search documents
```

### Analytics

```
GET    /api/analytics/dashboard           Dashboard metrics
GET    /api/analytics/daily-trends        Daily production trends
GET    /api/analytics/shift-summaries     Shift-wise summaries
GET    /api/analytics/machine-summaries   Machine performance
GET    /api/analytics/anomalies           Detected anomalies
```

### Health

```
GET    /health                            Health check
GET    /ready                             Readiness check
```

## Technology Choices & Rationale

| Component | Choice | Rationale |
|-----------|--------|-----------|
| Frontend Framework | Next.js 15 | SSR, built-in optimization, React ecosystem |
| Styling | TailwindCSS | Utility-first, fast development, responsive |
| UI Components | shadcn/ui | Customizable, accessible, production-ready |
| Analytics | Recharts | React-native, responsive, industry-standard |
| Backend Framework | FastAPI | Fast, modern, async support, auto-docs |
| Database ORM | SQLAlchemy | Flexible, multi-database support, mature |
| Database | SQLite + PostgreSQL | SQLite for dev, PostgreSQL for production |
| OCR | PaddleOCR | Multi-language, free, good accuracy |
| AI | Gemini API | Cost-effective, good for document processing |
| Container | Docker | Consistent environments, easy deployment |
| Orchestration | Docker Compose | Simple local development, easy scaling |

## Performance Characteristics

### Processing Times
- Document upload & save: ~100ms
- OCR processing: ~10-30 seconds (depending on image quality)
- AI extraction: ~5-15 seconds (API latency)
- Validation & anomaly detection: ~100ms
- Total pipeline: ~30-60 seconds per document

### Scalability Considerations
- Async processing via queue (Celery/RQ in production)
- Database connection pooling
- Redis caching for analytics
- CDN for static frontend assets
- Load balancing for multiple backend instances

### Capacity
- SQLite: ~100 documents (dev)
- PostgreSQL: Millions of documents
- File storage: Scale with S3/GCS
- Processing: 30+ documents/hour with single worker

## Security Considerations

- **API Authentication**: Basic token validation (add JWT in production)
- **File Upload**: Validate file types and size
- **Database**: Use environment variables for credentials
- **CORS**: Whitelist frontend origins
- **Input Validation**: Pydantic schemas validate all inputs
- **HTTPS**: Recommended for production
- **API Rate Limiting**: Add in production

## Error Handling

### Frontend
- Try-catch around all API calls
- User-friendly error messages
- Fallback to mock data for demo
- Form validation before submission

### Backend
- HTTP exception handling
- Logging all errors
- Graceful degradation (fallback to mock OCR/AI)
- Transaction rollback on failure

## Monitoring & Logging

### Frontend
- Browser console for development
- Error tracking (Sentry in production)
- Performance metrics (Web Vitals)

### Backend
- Application logs (Python logging module)
- Database query logging
- Processing pipeline telemetry
- Error traces with context

## Future Enhancements

1. **Real-time Updates**: WebSocket connections for live status
2. **Advanced ML**: Custom anomaly detection models
3. **Multi-language**: Support for multiple OCR languages
4. **Workflow Automation**: Custom rules engine
5. **Integration**: MES/ERP system connectors
6. **Mobile App**: React Native mobile client
7. **Advanced BI**: Data warehouse integration
8. **Microservices**: Scale to independent services
