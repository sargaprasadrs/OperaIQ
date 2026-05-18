"""OCR Service - Text extraction from images and PDFs"""

import io
from typing import List, Tuple
from PIL import Image
import logging
from app.core.config import settings

logger = logging.getLogger(__name__)

class OCRService:
    """OCR processing service"""

    def __init__(self):
        self.engine = settings.OCR_ENGINE
        self.initialized = False
        self._initialize()

    def _initialize(self):
        """Initialize OCR engine"""
        try:
            if self.engine == "paddleocr":
                from paddleocr import PaddleOCR
                self.ocr = PaddleOCR(use_angle_cls=True, lang='en')
            elif self.engine == "tesseract":
                import pytesseract
                self.ocr = pytesseract
            self.initialized = True
            logger.info(f"OCR engine {self.engine} initialized")
        except Exception as e:
            logger.error(f"Failed to initialize OCR: {e}")
            self.initialized = False

    async def extract_text(self, file_path: str) -> Tuple[str, dict]:
        """
        Extract text from image or PDF
        Returns: (extracted_text, confidence_data)
        """
        if not self.initialized:
            logger.warning("OCR not initialized, returning mock data")
            return self._mock_extract(file_path)

        try:
            # Handle image files
            if file_path.lower().endswith(('.png', '.jpg', '.jpeg', '.gif')):
                return await self._extract_from_image(file_path)
            
            # Handle PDF files
            elif file_path.lower().endswith('.pdf'):
                return await self._extract_from_pdf(file_path)
            
            else:
                logger.warning(f"Unsupported file type: {file_path}")
                return self._mock_extract(file_path)

        except Exception as e:
            logger.error(f"OCR extraction failed: {e}")
            return self._mock_extract(file_path)

    async def _extract_from_image(self, file_path: str) -> Tuple[str, dict]:
        """Extract text from image using OCR"""
        try:
            image = Image.open(file_path)
            
            if self.engine == "paddleocr":
                result = self.ocr.ocr(file_path, cls=True)
                text = "\n".join([line[0][0] for line in result[0]]) if result else ""
                confidences = [line[0][1] for line in result[0]] if result else []
                avg_confidence = sum(confidences) / len(confidences) if confidences else 0.5
                
                return text, {
                    "engine": "paddleocr",
                    "avg_confidence": avg_confidence,
                    "lines": len(result[0]) if result else 0
                }
            
            elif self.engine == "tesseract":
                data = self.ocr.image_to_data(image, output_type=self.ocr.Output.DICT)
                text = self.ocr.image_to_string(image)
                raw_confidences = data.get('conf', [])
                confidences = []
                for conf in raw_confidences:
                    try:
                        conf_val = float(conf)
                        if conf_val > 0:
                            confidences.append(conf_val / 100)
                    except (TypeError, ValueError):
                        continue
                avg_confidence = sum(confidences) / len(confidences) if confidences else 0.5
                
                return text, {
                    "engine": "tesseract",
                    "avg_confidence": avg_confidence,
                    "lines": len(confidences)
                }
        
        except Exception as e:
            logger.error(f"Image extraction failed: {e}")
            return self._mock_extract(file_path)

    async def _extract_from_pdf(self, file_path: str) -> Tuple[str, dict]:
        """Extract text from PDF"""
        try:
            # For MVP, we'll convert PDF to image and extract
            # In production, use PyPDF2 or similar
            logger.info(f"Extracting from PDF: {file_path}")
            
            # Mock PDF extraction
            return self._mock_extract(file_path)
        
        except Exception as e:
            logger.error(f"PDF extraction failed: {e}")
            return self._mock_extract(file_path)

    def _mock_extract(self, file_path: str) -> Tuple[str, dict]:
        """Return safe fallback OCR result without fabricating values."""
        return "", {
            "engine": "mock",
            "avg_confidence": 0.0,
            "source": "mock_data"
        }

# Global OCR service instance
_ocr_service = None

def get_ocr_service():
    """Get OCR service instance"""
    global _ocr_service
    if _ocr_service is None:
        _ocr_service = OCRService()
    return _ocr_service
