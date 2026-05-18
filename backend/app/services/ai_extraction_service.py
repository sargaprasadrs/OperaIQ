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
        deterministic_data, deterministic_conf = self._deterministic_extraction(ocr_text)
        if deterministic_conf.get("overall", 0.0) >= 0.55:
            return deterministic_data, deterministic_conf

        if not self.initialized:
            return deterministic_data, deterministic_conf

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

        return deterministic_data, deterministic_conf

    def _build_extraction_prompt(self, ocr_text: str) -> str:
        """Build extraction prompt for AI"""
        prompt = f"""Extract operational manufacturing data from the following OCR text and return as JSON.

OCR Text:
{ocr_text}

Extract the following fields (use null if not found):
- serial_number (integer)
- date (preserve source format like DD/MM/YY)
- shift (prefer Roman numerals I, II, III if present)
- employee_number (string, e.g., BT4710)
- operation_code (string/number)
- machine_number (string, e.g., MC-730)
- work_order_number (string/number)
- quantity_produced (integer)
- time_taken (number, in hours)

    "serial_number": ...,
Also include confidence scores for each field (0.0 to 1.0).

Return ONLY valid JSON, no additional text:
{{
    "serial_number": ...,
    "date": "...",
    "shift": "...",
    "employee_number": "...",
    "operation_code": "...",
    "machine_number": "...",
    "work_order_number": "...",
    "quantity_produced": ...,
    "time_taken": ...,
    "confidence_scores": {{
        "serial_number": ...,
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
            "serial_number": data.get("serial_number"),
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
        if normalized["serial_number"] is not None:
            normalized["serial_number"] = int(float(normalized["serial_number"]))
        if normalized["quantity_produced"]:
            normalized["quantity_produced"] = int(normalized["quantity_produced"])
        if normalized["time_taken"] is not None:
            normalized["time_taken"] = float(normalized["time_taken"])
        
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

    def _deterministic_extraction(self, ocr_text: str) -> Tuple[Dict[str, Any], Dict[str, float]]:
        """Regex-based extraction aligned to machine-shop tabular forms."""
        text = ocr_text or ""

        def first_match(pattern: str):
            m = re.search(pattern, text, flags=re.IGNORECASE)
            return m.group(1) if m else None

        serial_number = first_match(r"\b(?:S\.?\s*No\.?\s*)?(\d{1,2})\b")
        date = first_match(r"\b(\d{1,2}[/-]\d{1,2}[/-]\d{2,4})\b")
        shift = first_match(r"\b\d{1,2}[/-]\d{1,2}[/-]\d{2,4}\s+(I{1,3}|IV|V|A|B|C)\b")
        if shift is None:
            shift = first_match(r"\b(I{1,3}|IV|V|A|B|C)\b")
        employee_number = first_match(r"\b([A-Z]{1,3}\d{3,6})\b")
        machine_number = first_match(r"\b(M[A-Z]-\d{2,4}|M[A-Z]\d{4})\b")

        numeric_tokens = re.findall(r"\b\d{5,7}\b", text)
        operation_code = numeric_tokens[0] if len(numeric_tokens) > 0 else None
        work_order_number = numeric_tokens[1] if len(numeric_tokens) > 1 else None

        quantity_produced = None
        time_taken = None

        if work_order_number:
            idx = text.find(work_order_number)
            if idx != -1:
                tail = text[idx + len(work_order_number):]
                qty_match = re.search(r"\b(\d{1,4})\b", tail)
                if qty_match:
                    quantity_produced = int(qty_match.group(1))
                    post_qty = tail[qty_match.end():]
                    time_match = re.search(r"\b(\d{1,2}(?:\.\d)?)\b", post_qty)
                    if time_match:
                        time_taken = time_match.group(1)

        if quantity_produced is None:
            qty_candidates = [int(x) for x in re.findall(r"\b\d{1,3}\b", text)]
            for candidate in qty_candidates:
                if 1 <= candidate <= 10000 and str(candidate) not in {str(serial_number), "730", "780", "850"}:
                    quantity_produced = candidate
                    break

        if time_taken is None:
            time_taken = first_match(r"\b(\d{1,2}(?:\.\d)?)\b")
        decimal_times = re.findall(r"\b(\d{1,2}\.\d)\b", text)
        if decimal_times:
            time_taken = decimal_times[0]

        data = {
            "serial_number": int(serial_number) if serial_number else None,
            "date": date,
            "shift": shift,
            "employee_number": employee_number,
            "operation_code": operation_code,
            "machine_number": machine_number,
            "work_order_number": work_order_number,
            "quantity_produced": int(quantity_produced) if quantity_produced is not None else None,
            "time_taken": float(time_taken) if time_taken is not None else None,
        }

        scores = {}
        for field, value in data.items():
            scores[field] = 0.85 if value is not None else 0.0

        scores["overall"] = sum(scores.values()) / len(scores) if scores else 0.0
        return data, scores

# Global AI service instance
_ai_service = None

def get_ai_service():
    """Get AI service instance"""
    global _ai_service
    if _ai_service is None:
        _ai_service = AIExtractionService()
    return _ai_service
