# OperaiQ - Manufacturing Operational Intelligence Platform

An AI-powered operational intelligence and workflow automation platform for manufacturing environments.

## Features

- **AI-Assisted Document Processing**: Upload operational documents and automatically extract structured data
- **OCR Workflows**: Advanced text extraction from images and PDFs
- **AI Data Extraction**: Use Gemini or Ollama to structure unstructured data
- **Confidence Scoring**: Assess reliability of extracted information
- **Validation Engine**: Detect inconsistencies, anomalies, and validation errors
- **Human-in-the-Loop Review**: Manual review and correction interface
- **Manufacturing Analytics**: Dashboard with shift-wise, machine-wise, and daily trends
- **Search & History**: Full audit trail and historical record lookup

## Tech Stack

### Frontend
- Next.js 14 (App Router)
- TypeScript
- TailwindCSS
- shadcn/ui
- Recharts for analytics
- Zustand for state management

### Backend
- FastAPI
- SQLalchemy ORM
- SQLite / PostgreSQL
- Tesseract (default) with optional PaddleOCR add-on
- Google Gemini API for AI extraction
- Pydantic for validation

## Quick Start

### Prerequisites
- Node.js 18+
- Python 3.11+
- npm 9+
- Docker & Docker Compose (optional)

### Step-by-Step Installation (Windows)

1. From project root, run the setup script:
```bat
setup.bat
```

2. Create and update backend environment file:
```bat
copy backend\.env.example backend\.env
```
Set at least:
```env
GEMINI_API_KEY=your_api_key_here
```

3. Ensure frontend environment file exists:
```bat
copy frontend\.env.example frontend\.env.local
```

4. Start backend (Terminal 1):
```bat
cd backend
venv\Scripts\activate
python main.py
```

5. Start frontend (Terminal 2):
```bat
cd frontend
npm run dev
```

6. Open the app and docs:
- Frontend: http://localhost:3000
- Backend: http://localhost:8000
- API docs: http://localhost:8000/docs

### Step-by-Step Installation (macOS/Linux)

1. From project root:
```bash
chmod +x setup.sh
./setup.sh
```

2. Create backend env and set API key:
```bash
cp backend/.env.example backend/.env
```

3. Start backend (Terminal 1):
```bash
cd backend
source venv/bin/activate
python main.py
```

4. Start frontend (Terminal 2):
```bash
cd frontend
npm run dev
```

### Manual Installation (Alternative)

Backend:
```bash
cd backend
python -m venv venv
# Windows: venv\Scripts\activate
# macOS/Linux: source venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

Optional PaddleOCR install:
```bash
cd backend
# after activating venv
python -m pip install -r requirements-paddleocr.txt
```

If PaddleOCR install fails on Windows due to PyMuPDF/build tools, keep `OCR_ENGINE=tesseract` in `backend/.env`.

Frontend:
```bash
cd frontend
npm install
```

### Docker Setup

Run both frontend and backend with Docker Compose:

```bash
docker-compose up
```

This will start:
- Frontend: http://localhost:3000
- Backend API: http://localhost:8000
- API Docs: http://localhost:8000/docs

## Project Structure

```
OperaiQ/
├── frontend/
│   ├── src/
│   │   ├── app/                 # Next.js pages (App Router)
│   │   │   ├── page.tsx         # Dashboard
│   │   │   ├── upload/          # Document upload
│   │   │   ├── review/          # Review queue & detail
│   │   │   └── search/          # Search & history
│   │   ├── components/
│   │   │   ├── ui/              # shadcn/ui components
│   │   │   ├── layout/          # Main layout, sidebar
│   │   │   ├── upload-zone.tsx
│   │   │   └── dashboard-components.tsx
│   │   ├── services/            # API service layer
│   │   ├── lib/                 # Utilities & validation
│   │   ├── types/               # TypeScript types
│   │   └── hooks/               # Custom hooks
│   ├── package.json
│   ├── tailwind.config.ts
│   └── Dockerfile
│
├── backend/
│   ├── app/
│   │   ├── api/                 # FastAPI route handlers
│   │   │   ├── documents.py     # Document endpoints
│   │   │   ├── analytics.py     # Analytics endpoints
│   │   │   └── health.py        # Health checks
│   │   ├── models/              # SQLalchemy ORM models
│   │   ├── schemas/             # Pydantic schemas
│   │   ├── services/            # Business logic
│   │   │   ├── ocr_service.py
│   │   │   ├── ai_extraction_service.py
│   │   │   ├── validation_service.py
│   │   │   └── document_processing.py
│   │   ├── db/                  # Database config
│   │   ├── core/                # Core configuration
│   │   └── utils/               # Helper functions
│   ├── main.py                  # FastAPI app entry
│   ├── requirements.txt
│   ├── .env.example
│   ├── Dockerfile
│   └── uploads/                 # Uploaded files storage
│
├── docker-compose.yml
└── README.md
```

## API Documentation

Once backend is running, visit http://localhost:8000/docs for interactive API documentation (Swagger UI).

### Key Endpoints

**Documents**
- `POST /api/documents/upload` - Upload single document
- `POST /api/documents/batch-upload` - Upload multiple documents
- `GET /api/documents/review-queue` - Get documents needing review
- `GET /api/documents/{id}` - Get document details
- `PUT /api/documents/{id}` - Update document
- `POST /api/documents/{id}/approve` - Approve document
- `POST /api/documents/{id}/reject` - Reject document

**Analytics**
- `GET /api/analytics/dashboard` - Dashboard metrics
- `GET /api/analytics/daily-trends` - Daily production trends
- `GET /api/analytics/shift-summaries` - Shift-wise summaries
- `GET /api/analytics/machine-summaries` - Machine performance
- `GET /api/analytics/anomalies` - Detected anomalies

## Configuration

### Backend (.env)

```
DATABASE_URL=sqlite:///./operaiq.db
OCR_ENGINE=tesseract
AI_MODEL=gemini-pro
GEMINI_API_KEY=your_key_here
CONFIDENCE_THRESHOLD=0.6
```

### Frontend (.env.local)

```
NEXT_PUBLIC_API_URL=http://localhost:8000/api
```

## Features in Detail

### 1. Document Upload
- Drag-and-drop interface
- Support for PDF and images (PNG, JPG, GIF)
- Batch upload capability
- Real-time upload progress

### 2. OCR Processing
- Text extraction from images and PDFs
- Confidence scoring
- Support for PaddleOCR and Tesseract

### 3. AI Data Extraction
- Automatic field extraction using Gemini API
- Structured JSON output
- Confidence scores per field

### 4. Validation Engine
- Mandatory field checking
- Format validation (dates, machine codes, etc.)
- Anomaly detection
- Duplicate work order detection

### 5. Review Interface
- Side-by-side document and extraction view
- Inline editing of fields
- Visual confidence indicators
- AI insights panel

### 6. Analytics Dashboard
- Real-time metrics
- Daily production trends
- Shift-wise summaries
- Machine performance tracking
- Anomaly heatmap

### 7. Search & History
- Full-text search across documents
- Filter by shift, machine, status, date range
- Audit trail and traceability
- Export capabilities

## Workflow

```
Upload → OCR → AI Extraction → Confidence Scoring → Validation → Review Queue → Manual Review → Approve/Reject → Save to DB → Analytics
```

## Performance Considerations

- Documents typically process in 30-60 seconds
- Confidence threshold: 0.6 (60%)
- Max upload size: 50MB per file
- Review queue pagination: 20 items per page

## Future Enhancements

- [ ] Real-time WebSocket updates
- [ ] Advanced ML anomaly detection
- [ ] Multi-language OCR support
- [ ] Custom validation rule builder
- [ ] Integration with MES/ERP systems
- [ ] Mobile app
- [ ] Advanced reporting and BI integration
- [ ] Custom workflow automation

## Contributing

Contributions welcome! Please follow the existing code style and add tests for new features.

## License

MIT

## Support

For issues and feature requests, please create an issue on the repository.

---

**OperaiQ** - Operational Intelligence for Manufacturing
