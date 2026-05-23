"""OCR Service - text extraction from images and PDFs."""

import logging
from typing import Tuple

from app.core.config import settings

logger = logging.getLogger(__name__)


class OCRService:
    """OCR processing service using Chandra OCR only."""

    def __init__(self):
        self.initialized = False
        self.chandra_model = None
        self.chandra_method = settings.CHANDRA_METHOD.lower()
        self._initialize()

    def _initialize(self):
        """Initialize Chandra OCR."""

        try:
            from chandra.model import InferenceManager

            self.chandra_model = InferenceManager(method=self.chandra_method)
            self.initialized = True
            logger.info("Chandra OCR engine initialized successfully (method=%s)", self.chandra_method)
        except Exception as e:
            logger.error("Failed to initialize Chandra OCR: %s", e)
            self.initialized = False

    async def extract_text(self, file_path: str) -> Tuple[str, dict]:
        """
        Extract text from image or PDF
        Returns: (extracted_text, confidence_data)
        """
        if not self.initialized or self.chandra_model is None:
            logger.error("Chandra OCR is not initialized, returning empty OCR result")
            return self._mock_extract(file_path)

        try:
            extracted_text, metadata = await self._extract_with_chandra(file_path)
            if extracted_text.strip():
                return extracted_text, metadata

            logger.warning("Chandra returned no text for %s", file_path)
            return self._mock_extract(file_path)

        except Exception as e:
            logger.error(f"OCR extraction failed: {e}")
            return self._mock_extract(file_path)

    async def _extract_with_chandra(self, file_path: str) -> Tuple[str, dict]:
        """Extract OCR/layout text using Chandra OCR."""
        try:
            from chandra.input import load_file
            from chandra.model.schema import BatchInputItem

            config = {}
            if settings.CHANDRA_PAGE_RANGE:
                config["page_range"] = settings.CHANDRA_PAGE_RANGE

            images = load_file(file_path, config)
            if not images:
                logger.warning("Chandra returned no pages for %s", file_path)
                return "", {"engine": "chandra", "method": self.chandra_method, "pages": 0, "token_count": 0}

            batch = [
                BatchInputItem(image=image, prompt_type=settings.CHANDRA_PROMPT_TYPE)
                for image in images
            ]

            outputs = self.chandra_model.generate(
                batch,
                max_output_tokens=settings.CHANDRA_MAX_OUTPUT_TOKENS,
                include_images=settings.CHANDRA_INCLUDE_IMAGES,
                include_headers_footers=settings.CHANDRA_INCLUDE_HEADERS_FOOTERS,
            )

            page_texts = []
            pages = []
            total_tokens = 0

            for page_index, output in enumerate(outputs):
                page_text = (output.markdown or output.html or output.raw or "").strip()
                if page_text:
                    page_texts.append(page_text)

                total_tokens += int(getattr(output, "token_count", 0) or 0)
                pages.append(
                    {
                        "page_index": page_index,
                        "markdown": output.markdown,
                        "html": output.html,
                        "raw": output.raw,
                        "token_count": getattr(output, "token_count", 0),
                        "error": getattr(output, "error", False),
                    }
                )

            extracted_text = "\n\n".join(page_texts).strip()
            logger.info("Chandra extracted %s page(s) with %s total tokens", len(outputs), total_tokens)

            return extracted_text, {
                "engine": "chandra",
                "method": self.chandra_method,
                "pages": len(outputs),
                "token_count": total_tokens,
                "page_results": pages,
            }

        except Exception as e:
            logger.error(f"Chandra OCR extraction failed: {e}")
            return self._mock_extract(file_path)


    def _mock_extract(self, file_path: str) -> Tuple[str, dict]:
        """Return safe fallback OCR result without fabricating values."""
        return "", {
            "engine": "chandra",
            "avg_confidence": 0.0,
            "source": "chandra_unavailable"
        }

# Global OCR service instance
_ocr_service = None

def get_ocr_service():
    """Get OCR service instance"""
    global _ocr_service
    if _ocr_service is None:
        _ocr_service = OCRService()
    return _ocr_service
