# OperaiQ Quick Reference Guide

## 🚀 Start the Application

### Option 1: Docker (Recommended)
```bash
cd OperaiQ
docker-compose up
```
- Frontend: http://localhost:3000
- Backend: http://localhost:8000
- API Docs: http://localhost:8000/docs

### Option 2: Local Development

**Terminal 1 - Backend:**
```bash
cd backend
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt
python main.py
```

**Terminal 2 - Frontend:**
```bash
cd frontend
npm install
npm run dev
```

### Option 3: Automated Setup
```bash
./setup.sh        # macOS/Linux
setup.bat         # Windows
```

---

## 📋 Application Workflows

### Workflow 1: Upload & Process Document

1. Go to **Upload** page (http://localhost:3000/upload)
2. Drag-drop document or click to select
3. Click "Upload" button
4. System automatically processes:
   - OCR text extraction
   - AI field structuring
   - Validation checks
   - Anomaly detection
5. Document moves to **Review Queue**

### Workflow 2: Review & Approve Document

1. Go to **Review Queue** (http://localhost:3000/review)
2. Click "View" button on any document
3. On **Review Detail** page:
   - Left side: Document preview
   - Right side: Extracted fields
   - Bottom: Validation warnings
   - Panel: AI insights & anomalies
4. Edit any field if needed
5. Click "Approve & Save" button
6. Document marked as "Approved"

### Workflow 3: Search Historical Records

1. Go to **Search & History** (http://localhost:3000/search)
2. Enter search query (filename, machine, work order)
3. Apply filters (shift, machine, status, date range)
4. Click "Search"
5. View results with confidence scores
6. Click "View" to open any record

### Workflow 4: View Dashboard

1. Go to **Dashboard** (http://localhost:3000/)
2. View real-time metrics:
   - Total uploads, processed, pending, failures, approved
   - Daily production trends (chart)
   - Shift-wise output (chart)
   - Machine performance
   - Recent anomalies
   - Recent uploads table

---

## 🔌 API Reference

### Base URL
```
http://localhost:8000/api
```

### Authentication
Currently no authentication required (add JWT in production)

### Document Endpoints

#### Upload Document
```http
POST /documents/upload
Content-Type: multipart/form-data

file: <file>
```

#### Get Review Queue
```http
GET /documents/review-queue?page=1&limit=20
```

#### Get Document Details
```http
GET /documents/{document_id}
```

#### Update Document
```http
PUT /documents/{document_id}
Content-Type: application/json

{
  "extracted_data": {
    "date": "2024-01-15",
    "shift": "A",
    "quantity_produced": 2500
  },
  "notes": "Optional notes"
}
```

#### Approve Document
```http
POST /documents/{document_id}/approve
Content-Type: application/json

{
  "extracted_data": {
    "date": "2024-01-15"
  },
  "approved_by": "user@example.com",
  "notes": "Optional notes"
}
```

#### Reject Document
```http
POST /documents/{document_id}/reject
Content-Type: application/json

{
  "reason": "Reason for rejection"
}
```

#### Search Documents
```http
GET /documents?search_query=MX0001&shift=A&status=approved&page=1&limit=20
```

### Analytics Endpoints

#### Dashboard Analytics
```http
GET /analytics/dashboard
```

Response:
```json
{
  "total_uploads": 247,
  "total_processed": 234,
  "pending_review": 8,
  "validation_failures": 5,
  "approved_records": 226,
  "daily_trends": [...],
  "shift_summaries": [...],
  "machine_summaries": [...],
  "anomalies": [...]
}
```

#### Daily Trends
```http
GET /analytics/daily-trends?days=30
```

#### Shift Summaries
```http
GET /analytics/shift-summaries?days=7
```

#### Machine Summaries
```http
GET /analytics/machine-summaries?days=30
```

#### Recent Anomalies
```http
GET /analytics/anomalies?limit=10
```

---

## 📝 Configuration

### Backend (.env)

```env
# Database
DATABASE_URL=sqlite:///./operaiq.db

# OCR
OCR_ENGINE=easyocr
# Optional: use Chandra OCR when you have a vLLM or HF backend configured
# OCR_ENGINE=chandra
# CHANDRA_METHOD=vllm
# CHANDRA_METHOD=hf

# AI
AI_MODEL=gemini-pro
GEMINI_API_KEY=your_api_key_here

# Processing
CONFIDENCE_THRESHOLD=0.6
MAX_UPLOAD_SIZE=52428800
```

### Frontend (.env.local)

```env
NEXT_PUBLIC_API_URL=http://localhost:8000/api
```

---

## 🗂️ File Organization

**Frontend Key Files:**
```
src/app/                    # Pages
src/components/ui/          # Base UI components
src/components/layout/      # Main layout
src/services/api.ts        # API client
src/lib/validation.ts      # Validation logic
src/types/index.ts         # TypeScript types
```

**Backend Key Files:**
```
app/api/                   # API routes
app/services/              # Business logic
app/models/                # Database models
app/schemas/               # Data validation
app/core/config.py         # Configuration
```

---

## 🐛 Debugging

### Frontend Issues

**Port already in use:**
```bash
# Kill process on port 3000
lsof -ti:3000 | xargs kill -9
```

**Clear cache and reinstall:**
```bash
rm -rf .next node_modules
npm install
npm run dev
```

**Check environment:**
```bash
cat .env.local
# Make sure NEXT_PUBLIC_API_URL is set correctly
```

### Backend Issues

**Port already in use:**
```bash
# Kill process on port 8000
lsof -ti:8000 | xargs kill -9
```

**Check database:**
```bash
# SQLite
sqlite3 operaiq.db ".tables"

# Or check file exists
ls -la backend/operaiq.db
```

**View logs:**
```bash
# Backend logs are printed to console
# Check for any ERROR or WARNING messages
```

**Test API manually:**
```bash
curl http://localhost:8000/health
curl http://localhost:8000/docs
```

---

## 🔍 Understanding the Code

### Key Classes/Functions

**Frontend:**
- `documentService` - API calls
- `ValidationService` - Client validation
- `ConfidenceIndicator` - Confidence visualization
- `StatusBadge` - Status display
- `AnomalyCard` - Anomaly display

**Backend:**
- `OCRService` - Text extraction
- `AIExtractionService` - Field extraction
- `ValidationService` - Data validation
- `DocumentProcessingService` - Pipeline orchestration
- `Document` model - Data storage

### Data Flow Example

```
User Uploads PDF
    ↓
app/api/documents.py: upload_document()
    ↓
DocumentProcessingService.process_document()
    ↓
OCRService.extract_text(pdf_path)
    → Returns: ocr_text, confidence
    ↓
AIExtractionService.extract_structured_data(ocr_text)
    → Returns: extracted_data, field_confidences
    ↓
ValidationService.validate(extracted_data)
    → Returns: validation_errors
    ↓
ValidationService.detect_anomalies(...)
    → Returns: anomalies list
    ↓
Document saved to database
    ↓
Frontend fetches via API
    ↓
Review Queue shows document
```

---

## 📊 Database Schema

### Documents Table
```sql
CREATE TABLE documents (
  id VARCHAR PRIMARY KEY,
  filename VARCHAR,
  file_path VARCHAR,
  status VARCHAR,           -- processing, needs_review, approved, failed
  validation_status VARCHAR,  -- valid, invalid, pending
  confidence_score FLOAT,
  extracted_data JSON,
  ocr_text TEXT,
  validation_errors JSON,
  upload_timestamp DATETIME,
  processed_timestamp DATETIME,
  approved_timestamp DATETIME,
  notes TEXT
)
```

---

## 🎯 Common Tasks

### Add a New Validation Rule

1. Edit `backend/app/services/validation_service.py`
2. In `ValidationService.validate()` method:
```python
if extracted_data.get("field_name"):
    if not is_valid(extracted_data["field_name"]):
        errors.append({
            "field": "field_name",
            "message": "Error message",
            "severity": "error"
        })
```
3. Restart backend

### Add a New Dashboard Widget

1. Edit `frontend/src/app/page.tsx`
2. Add component:
```jsx
<Card>
  <CardHeader>
    <CardTitle>New Widget</CardTitle>
  </CardHeader>
  <CardContent>
    {/* Content */}
  </CardContent>
</Card>
```

### Add a New API Endpoint

1. Create route in `backend/app/api/documents.py` or `analytics.py`
2. Define schema in `backend/app/schemas/document.py`
3. Implement logic in services
4. Call from frontend via `documentService` in `frontend/src/services/api.ts`

---

## 🚢 Deployment Checklist

- [ ] Update .env with production values
- [ ] Set GEMINI_API_KEY
- [ ] Configure PostgreSQL for production
- [ ] Enable HTTPS/SSL
- [ ] Set up database backups
- [ ] Configure CORS for production domain
- [ ] Set up logging and monitoring
- [ ] Test all API endpoints
- [ ] Load test with expected volume
- [ ] Set up error tracking (Sentry)
- [ ] Configure CDN for static assets
- [ ] Set up automated deployments

---

## 📞 Getting Help

1. Check **README.md** for overview
2. Check **ARCHITECTURE.md** for design details
3. Check **DEPLOYMENT.md** for deployment options
4. Visit **http://localhost:8000/docs** for API documentation
5. Check inline code comments
6. Review error logs

---

## 🎓 Learning Resources

**Frontend Tech:**
- Next.js: https://nextjs.org/docs
- TypeScript: https://www.typescriptlang.org/docs
- TailwindCSS: https://tailwindcss.com/docs
- shadcn/ui: https://ui.shadcn.com

**Backend Tech:**
- FastAPI: https://fastapi.tiangolo.com
- SQLAlchemy: https://docs.sqlalchemy.org
- Pydantic: https://docs.pydantic.dev

**DevOps:**
- Docker: https://docs.docker.com
- Docker Compose: https://docs.docker.com/compose

---

## 💡 Tips & Tricks

1. **Mock Data**: System uses mock data if APIs fail - great for testing UI
2. **Hot Reload**: Frontend hot-reloads on save, backend requires restart
3. **API Testing**: Use http://localhost:8000/docs for interactive API testing
4. **Database Reset**: Delete `operaiq.db` to start fresh
5. **Debugging**: Check browser console (F12) for frontend errors
6. **Logs**: Backend logs printed to console in real-time

---

Good luck with OperaiQ! 🚀
