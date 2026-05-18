"""Initialize database with sample data"""

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from datetime import datetime
import uuid

from app.models.document import Base, Document, DocumentStatus, ValidationStatus
from app.core.config import settings

def init_sample_data():
    """Initialize sample data for demo"""
    engine = create_engine(settings.DATABASE_URL)
    Base.metadata.create_all(bind=engine)
    SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    db = SessionLocal()

    try:
        # Check if data already exists
        if db.query(Document).count() > 0:
            print("Sample data already exists")
            return

        # Create sample documents
        sample_docs = [
            {
                "filename": "shift_a_2024_01_15.pdf",
                "status": DocumentStatus.APPROVED,
                "validation_status": ValidationStatus.VALID,
                "confidence_score": 0.94,
                "extracted_data": {
                    "date": "2024-01-15",
                    "shift": "A",
                    "employee_number": "EMP2451",
                    "operation_code": "OP-0824",
                    "machine_number": "MX0001",
                    "work_order_number": "WO-2024-001847",
                    "quantity_produced": 2450,
                    "time_taken": 285,
                },
            },
            {
                "filename": "shift_b_report.png",
                "status": DocumentStatus.NEEDS_REVIEW,
                "validation_status": ValidationStatus.PENDING,
                "confidence_score": 0.76,
                "extracted_data": {
                    "date": "2024-01-15",
                    "shift": "B",
                    "employee_number": "EMP1823",
                    "operation_code": "OP-0825",
                    "machine_number": "MX0002",
                    "work_order_number": "WO-2024-001848",
                    "quantity_produced": 1850,
                    "time_taken": 240,
                },
            },
            {
                "filename": "production_data.jpg",
                "status": DocumentStatus.APPROVED,
                "validation_status": ValidationStatus.VALID,
                "confidence_score": 0.91,
                "extracted_data": {
                    "date": "2024-01-15",
                    "shift": "C",
                    "employee_number": "EMP3012",
                    "operation_code": "OP-0826",
                    "machine_number": "MX0003",
                    "work_order_number": "WO-2024-001849",
                    "quantity_produced": 1950,
                    "time_taken": 260,
                },
            },
        ]

        for doc_data in sample_docs:
            doc = Document(
                id=str(uuid.uuid4()),
                filename=doc_data["filename"],
                status=doc_data["status"],
                validation_status=doc_data["validation_status"],
                confidence_score=doc_data["confidence_score"],
                extracted_data=doc_data["extracted_data"],
                upload_timestamp=datetime.utcnow(),
            )
            db.add(doc)

        db.commit()
        print("✅ Sample data initialized successfully")

    except Exception as e:
        print(f"❌ Error initializing sample data: {e}")
        db.rollback()
    finally:
        db.close()

if __name__ == "__main__":
    init_sample_data()
