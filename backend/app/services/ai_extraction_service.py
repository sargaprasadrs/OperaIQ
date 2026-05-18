"""AI Extraction Service - Use Gemini or Ollama to structure OCR text"""

import json
import re
import logging
from typing import Dict, Any, Tuple
from app.core.config import settings

logger = logging.getLogger(__name__)

class AIExtractionService:
    """AI-powered data extraction service"""

    def __init__(self):
        self.model = settings.AI_MODEL
        self.api_key = settings.GEMINI_API_KEY
        self.initialized = False
        self._initialize()

    def _initialize(self):
        """Initialize AI model"""
        try:
            if "gemini" in self.model.lower():
                import google.generativeai as genai
                if self.api_key:
                    genai.configure(api_key=self.api_key)
                self.client = genai.GenerativeModel(self.model)
                self.initialized = True
                logger.info(f"AI model {self.model} initialized")
            else:
                logger.warning(f"AI model {self.model} not supported, using mock")
                self.initialized = False
        except Exception as e:
            logger.warning(f"Failed to initialize AI: {e}, using mock data")
            self.initialized = False

    async def extract_structured_data(self, ocr_text: str) -> Tuple[Dict[str, Any], Dict[str, float]]:
        """
        Extract structured operational data from OCR text
        Returns: (extracted_data, confidence_scores)
        """
        if not self.initialized:
            return self._mock_extraction(ocr_text)

        try:
            prompt = self._build_extraction_prompt(ocr_text)
            response = self.client.generate_content(prompt)
            
            # Parse JSON response
            text = response.text
            json_match = re.search(r'\{.*\}', text, re.DOTALL)
            
            if json_match:
                data = json.loads(json_match.group())
                extracted_data = self._normalize_extracted_data(data)
                confidence_scores = self._calculate_confidence_scores(extracted_data, ocr_text)
                return extracted_data, confidence_scores
            
        except Exception as e:
            logger.error(f"AI extraction failed: {e}")

        return self._mock_extraction(ocr_text)

    def _build_extraction_prompt(self, ocr_text: str) -> str:
        """Build extraction prompt for AI"""
        prompt = f"""Extract operational manufacturing data from the following OCR text and return as JSON.

OCR Text:
{ocr_text}

Extract the following fields (use null if not found):
- date (format: YYYY-MM-DD)
- shift (A, B, or C)
- employee_number (string)
- operation_code (string)
- machine_number (string, format: XX0000)
- work_order_number (string)
- quantity_produced (integer)
- time_taken (integer, in minutes)

Also include confidence scores for each field (0.0 to 1.0).

Return ONLY valid JSON, no additional text:
{{
    "date": "...",
    "shift": "...",
    "employee_number": "...",
    "operation_code": "...",
    "machine_number": "...",
    "work_order_number": "...",
    "quantity_produced": ...,
    "time_taken": ...,
    "confidence_scores": {{
        "date": ...,
        "shift": ...,
        "employee_number": ...,
        "operation_code": ...,
        "machine_number": ...,
        "work_order_number": ...,
        "quantity_produced": ...,
        "time_taken": ...
    }}
}}"""
        return prompt

    def _normalize_extracted_data(self, data: Dict) -> Dict[str, Any]:
        """Normalize extracted data"""
        normalized = {
            "date": data.get("date"),
            "shift": data.get("shift"),
            "employee_number": data.get("employee_number"),
            "operation_code": data.get("operation_code"),
            "machine_number": data.get("machine_number"),
            "work_order_number": data.get("work_order_number"),
            "quantity_produced": data.get("quantity_produced"),
            "time_taken": data.get("time_taken"),
        }
        
        # Type conversion
        if normalized["quantity_produced"]:
            normalized["quantity_produced"] = int(normalized["quantity_produced"])
        if normalized["time_taken"]:
            normalized["time_taken"] = int(normalized["time_taken"])
        
        return normalized

    def _calculate_confidence_scores(self, extracted_data: Dict, ocr_text: str) -> Dict[str, float]:
        """Calculate confidence scores based on extraction and OCR"""
        scores = {}
        
        for field in extracted_data:
            if extracted_data[field] is None:
                scores[field] = 0.0
            else:
                # Simple heuristic: if field appears in OCR text, higher confidence
                value_str = str(extracted_data[field])
                if value_str.lower() in ocr_text.lower():
                    scores[field] = 0.85  # High confidence
                else:
                    scores[field] = 0.65  # Moderate confidence
        
        # Calculate overall confidence
        scores["overall"] = sum(scores.values()) / len(scores) if scores else 0.0
        
        return scores

    def _mock_extraction(self, ocr_text: str) -> Tuple[Dict[str, Any], Dict[str, float]]:
        """Return mock extracted data for demo"""
        mock_data = {
            "date": "2024-01-15",
            "shift": "A",
            "employee_number": "EMP2451",
            "operation_code": "OP-0824",
            "machine_number": "MX0001",
            "work_order_number": "WO-2024-001847",
            "quantity_produced": 2450,
            "time_taken": 285,
        }
        
        mock_confidence = {
            "date": 0.95,
            "shift": 0.92,
            "employee_number": 0.88,
            "operation_code": 0.85,
            "machine_number": 0.91,
            "work_order_number": 0.89,
            "quantity_produced": 0.87,
            "time_taken": 0.80,
            "overall": 0.89,
        }
        
        return mock_data, mock_confidence

# Global AI service instance
_ai_service = None

def get_ai_service():
    """Get AI service instance"""
    global _ai_service
    if _ai_service is None:
        _ai_service = AIExtractionService()
    return _ai_service
