"""LLM-based extraction service with multi-provider support."""

import json
import logging
import re
from typing import Dict, Any, Tuple, Optional

import requests

try:
    from openai import OpenAI
except Exception:  # pragma: no cover - optional dependency guard
    OpenAI = None

from app.core.config import settings

logger = logging.getLogger(__name__)


class LLMExtractionService:
    """Extract structured data from OCR text using configurable LLM providers."""

    def __init__(self):
        # Hugging Face router / OpenAI-compatible client
        self.hf_token = self._clean_token(settings.HF_TOKEN) or self._clean_token(settings.HUGGING_FACE_API_KEY)
        self.hf_router_base_url = settings.HF_ROUTER_BASE_URL or "https://router.huggingface.co/v1"
        self.hf_router_model = settings.HF_ROUTER_MODEL or settings.LLM_MODEL
        self.hf_router_client = (
            OpenAI(base_url=self.hf_router_base_url, api_key=self.hf_token)
            if OpenAI and self.hf_token
            else None
        )

        # Legacy Hugging Face inference endpoint
        self.legacy_hf_api_key = self._clean_token(settings.HUGGING_FACE_API_KEY)
        self.legacy_hf_model = settings.LLM_MODEL
        self.legacy_hf_api_url = f"https://api-inference.huggingface.co/models/{self.legacy_hf_model}"

        # Ollama (local)
        self.ollama_url = settings.OLLAMA_URL.rstrip('/') if getattr(settings, 'OLLAMA_URL', '') else ""
        self.ollama_model = getattr(settings, 'OLLAMA_MODEL', 'mistral')

        # Qwen
        self.qwen_api_url = getattr(settings, 'QWEN_API_URL', '')
        self.qwen_api_key = getattr(settings, 'QWEN_API_KEY', '')

        raw_priority = getattr(settings, 'LLM_PROVIDER_PRIORITY', '') or "hf_router,ollama,qwen,huggingface,regex"
        self.provider_priority = [item.strip().lower() for item in raw_priority.split(',') if item.strip()]
        self.initialized = any([
            self.hf_router_client is not None,
            bool(self.legacy_hf_api_key),
            bool(self.ollama_url),
            bool(self.qwen_api_url and self.qwen_api_key),
        ])

        logger.info("LLM provider priority: %s", self.provider_priority)
        if self.initialized:
            logger.info("LLMExtractionService initialized with configured providers")
        else:
            logger.warning("No LLM providers configured; using regex fallback only")

    async def extract_structured_data(self, ocr_text: str) -> Tuple[Dict[str, Any], Dict[str, float]]:
        """Extract structured operational data from OCR text."""
        if not ocr_text or not ocr_text.strip():
            logger.warning("Empty OCR text provided")
            return self._fallback_extraction()

        prompt = self._build_extraction_prompt(ocr_text)

        for provider in self.provider_priority:
            try:
                generated_text = self._try_provider(provider, prompt)
                if not generated_text:
                    continue

                logger.debug("Provider %s raw output: %s", provider, generated_text)
                json_text = self._extract_json_block(generated_text)
                if not json_text:
                    logger.warning("%s response did not contain JSON", provider)
                    continue

                data = self._parse_model_json(json_text)
                if data is None:
                    logger.warning("%s produced JSON but parsing failed, attempting regex fallback on model output", provider)
                    # Try to salvage values from the raw generated text
                    data = self._extract_from_model_text(generated_text)
                    if not data:
                        logger.warning("Fallback parsing of model output failed for %s", provider)
                        continue

                extracted = self._normalize_extracted_data(data)
                scores = self._calculate_confidence_scores(extracted, ocr_text)
                logger.info("%s extraction successful (overall %.2f%%)", provider, scores.get('overall', 0.0) * 100)
                return extracted, scores
            except Exception as e:
                logger.error("Provider %s failed: %s", provider, e)
                continue

        return self._regex_extraction(ocr_text)

    def _clean_token(self, value: Optional[str]) -> str:
        if not value:
            return ""
        cleaned = str(value).strip()
        if not cleaned or cleaned.lower().startswith("your_"):
            return ""
        return cleaned
    def _try_provider(self, provider: str, prompt: str) -> str:
        if provider in ("hf_router", "openai"):
            if self.hf_router_client is None:
                return ""
            logger.info("Trying Hugging Face router provider")
            return self._call_hf_router(prompt)

        if provider == "ollama":
            if not self.ollama_url:
                return ""
            logger.info("Trying Ollama provider")
            return self._call_ollama(prompt)

        if provider == "qwen":
            if not (self.qwen_api_url and self.qwen_api_key):
                return ""
            logger.info("Trying Qwen provider")
            return self._call_qwen(prompt)

        if provider == "huggingface":
            if not self.legacy_hf_api_key:
                return ""
            logger.info("Trying legacy Hugging Face provider")
            return self._call_legacy_huggingface(prompt)

        if provider == "regex":
            return json.dumps(self._regex_extraction(prompt)[0])

        logger.debug("Skipping unknown provider %s", provider)
        return ""

    def _call_hf_router(self, prompt: str) -> str:
        completion = self.hf_router_client.chat.completions.create(
            model=self.hf_router_model,
            messages=[
                {"role": "user", "content": prompt}
            ],
            temperature=0.1,
            max_tokens=500,
        )
        if not completion.choices:
            return ""
        message = completion.choices[0].message
        content = getattr(message, 'content', None)
        return content or str(message)

    def _call_legacy_huggingface(self, prompt: str) -> str:
        headers = {"Authorization": f"Bearer {self.legacy_hf_api_key}"}
        payload = {"inputs": prompt, "parameters": {"max_new_tokens": 500, "temperature": 0.1}}
        try:
            resp = requests.post(self.legacy_hf_api_url, headers=headers, json=payload, timeout=30)
            resp.raise_for_status()
            result = resp.json()
            if isinstance(result, list) and result:
                return result[0].get("generated_text", "") or ""
            return result.get("generated_text", "") or ""
        except Exception as e:
            logger.error("Legacy Hugging Face call failed: %s", e)
            return ""

    def _call_ollama(self, prompt: str) -> str:
        url = f"{self.ollama_url}/api/generate"
        payload = {"model": self.ollama_model, "prompt": prompt, "stream": False, "options": {"temperature": 0.1}}
        try:
            resp = requests.post(url, json=payload, timeout=30)
            resp.raise_for_status()
            data = resp.json()
            if isinstance(data, dict):
                return data.get("response", "") or data.get("output", "") or data.get("content", "") or ""
            return ""
        except Exception as e:
            logger.error("Ollama call failed: %s", e)
            return ""

    def _call_qwen(self, prompt: str) -> str:
        headers = {"Authorization": f"Bearer {self.qwen_api_key}", "Content-Type": "application/json"}
        payload = {"prompt": prompt, "max_tokens": 500, "temperature": 0.1}
        try:
            resp = requests.post(self.qwen_api_url, headers=headers, json=payload, timeout=30)
            resp.raise_for_status()
            data = resp.json()
            if isinstance(data, dict):
                choices = data.get("choices")
                if choices and isinstance(choices, list):
                    first = choices[0]
                    if isinstance(first, dict):
                        message = first.get("message") or {}
                        return first.get("text") or message.get("content") or ""
                    if isinstance(first, str):
                        return first
                return data.get("result") or data.get("output") or data.get("text") or ""
            return ""
        except Exception as e:
            logger.error("Qwen call failed: %s", e)
            return ""

    def _build_extraction_prompt(self, ocr_text: str) -> str:
                # Use a clear JSON schema (use null for unknowns) and a short example to
                # encourage consistent JSON-only output. Avoid angle-bracket placeholders
                # which may confuse some models.
                return f"""Extract manufacturing operational data from this OCR text and return ONLY valid JSON.

OCR TEXT:
{ocr_text}

Return these fields. Use null when a field cannot be found.

Expected JSON schema (return exactly this structure, no extra text):
{{
    "serial_number": null,
    "date": null,
    "shift": null,
    "employee_number": null,
    "operation_code": null,
    "machine_number": null,
    "work_order_number": null,
    "quantity_produced": null,
    "time_taken": null
}}

Example (for guidance only):
{{
    "serial_number": 1,
    "date": "19/05/2026",
    "shift": "A",
    "employee_number": "BT4710",
    "operation_code": "OP12",
    "machine_number": "MC-730",
    "work_order_number": "WO123",
    "quantity_produced": 120,
    "time_taken": 8
}}
"""

    def _extract_json_block(self, text: str) -> Optional[str]:
        if not text:
            return None
        start = text.find('{')
        end = text.rfind('}')
        if start == -1 or end == -1 or end <= start:
            return None
        return text[start:end + 1]

    def _extract_from_model_text(self, text: str) -> Optional[Dict[str, Any]]:
        """Attempt to extract fields from model output using regex when JSON parsing fails."""
        if not text:
            return None

        def extract_array_value(key: str):
            # Match "Key": [ ... ] and return last non-null quoted or numeric token
            p = re.search(rf'"?{re.escape(key)}"?\s*:\s*\[([^\]]+)\]', text, flags=re.IGNORECASE)
            if p:
                inner = p.group(1)
                # find quoted strings or numbers
                tokens = re.findall(r'"([^"]+)"|([0-9]+\.?[0-9]*)|\bnull\b', inner)
                # tokens is list of tuples, pick last non-empty non-'null'
                vals = []
                for tup in tokens:
                    val = tup[0] or tup[1]
                    if val and val.lower() != 'null' and val.lower() != 'number':
                        vals.append(val)
                if vals:
                    return vals[-1]
            return None

        def find_pattern(patterns, default=None):
            for p in patterns:
                m = re.search(p, text, flags=re.IGNORECASE)
                if m:
                    for g in m.groups():
                        if g and g.lower() != 'null' and g.lower() != 'number':
                            return g
            return default

        serial_number = extract_array_value('serial_number') or find_pattern([
            r'serial[_ ]?number[^0-9A-Za-z\n\r:]*([A-Z0-9-]+)'
        ])
        date = extract_array_value('Date') or find_pattern([
            r'Date[^\d]*(\d{1,2}[-/]\d{1,2}[-/]\d{2,4})'
        ])
        shift = extract_array_value('Shift') or find_pattern([
            r'Shift[^A-Za-z0-9]*([A-Z0-9]+)'
        ])
        employee_number = extract_array_value('Employee_number') or extract_array_value('Employee') or find_pattern([
            r'Employee[_ ]?number[^A-Za-z0-9]*([A-Z]{1,3}\d{3,6})'
        ])
        operation_code = extract_array_value('Operation_code') or find_pattern([
            r'Operation[_ ]?code[^A-Za-z0-9]*([A-Z0-9]{1,8})'
        ])
        machine_number = extract_array_value('Machine_number') or find_pattern([
            r'Machine[_ ]?number[^A-Za-z0-9]*([A-Z0-9-]+)'
        ])
        work_order_number = extract_array_value('Work_order_number') or extract_array_value('Work_order') or find_pattern([
            r'Work[_ ]?order[^A-Za-z0-9]*([A-Z0-9-]+)'
        ])
        quantity_produced = extract_array_value('Quantity_produced') or find_pattern([
            r'Quantity[_ ]?produced[^0-9]*([0-9]+)'
        ])
        time_taken = extract_array_value('Time_taken') or find_pattern([
            r'Time[_ ]?taken[^0-9]*([0-9]+\.?[0-9]*)'
        ])

        data = {
            "serial_number": serial_number,
            "date": date,
            "shift": shift,
            "employee_number": employee_number,
            "operation_code": operation_code,
            "machine_number": machine_number,
            "work_order_number": work_order_number,
            "quantity_produced": int(quantity_produced) if quantity_produced else None,
            "time_taken": float(time_taken) if time_taken else None,
        }

        # If no useful fields found, return None
        if all(v is None for v in data.values()):
            return None
        return data

    def _parse_model_json(self, text: str) -> Optional[Dict[str, Any]]:
        """Try to parse model output as JSON; apply simple sanitizations on failure.

        Returns dict on success, or None on failure.
        """
        try:
            return json.loads(text)
        except Exception:
            # Basic sanitizations: remove backticks, fix single quotes, remove trailing commas
            cleaned = text.replace('`', '')
            # Attempt to convert single quotes to double quotes when safe
            cleaned = re.sub(r"(?<=[:\[,\{\s])'([^']*)'(?=[,\]\}\s])", r'"\1"', cleaned)
            cleaned = cleaned.replace("'", '"')
            # Remove trailing commas before closing brace/bracket
            cleaned = re.sub(r",\s*}(?!\})", "}", cleaned)
            cleaned = re.sub(r",\s*](?!\])", "]", cleaned)
            try:
                return json.loads(cleaned)
            except Exception:
                logger.debug("Failed to parse model JSON even after sanitization. Raw: %s", text)
                return None

    def _regex_extraction(self, ocr_text: str) -> Tuple[Dict[str, Any], Dict[str, float]]:
        text = ocr_text or ""

        def find_pattern(pattern: str, default=None):
            match = re.search(pattern, text, flags=re.IGNORECASE)
            return match.group(1) if match else default

        serial_number = find_pattern(r"(?:S\.??\s*[Nn]o\.??|Sl\.??|S#)\s*[:=]?\s*(\d+)")
        date = find_pattern(r"(?:[Dd]ate|DOC?)[:\s=]*(\d{1,2}[-/]\d{1,2}[-/]\d{2,4})")
        shift = find_pattern(r"(?:[Ss]hift)[:\s=]*([IiVv]+|[A-C]|[0-9]+)")
        employee_number = find_pattern(r"(?:[Ee]mp\.??|[Ee]mployee)[:\s=]*([A-Z]{1,3}\d{3,6})")
        operation_code = find_pattern(r"(?:[Oo]p(?:eration)?|OP)[:\s=]*([A-Z0-9]{2,8})")
        machine_number = find_pattern(r"(?:[Mm]achine|MC?|MA)[:\s=]*([A-Z0-9]{1,3}[-]?\d{2,4})")
        work_order_number = find_pattern(r"(?:WO|[Ww]ork\s*[Oo]rder)[:\s=]*([A-Z0-9]{2,10})")
        quantity_produced = find_pattern(r"(?:[Qq]uantity|[Qq]ty|[Pp]roduced)[:\s=]*(\d+)")
        time_taken = find_pattern(r"(?:[Tt]ime|Hours?|hrs?)[:\s=]*(\d+\.?\d*)")

        extracted = {
            "serial_number": int(serial_number) if serial_number else None,
            "date": date,
            "shift": shift,
            "employee_number": employee_number,
            "operation_code": operation_code,
            "machine_number": machine_number,
            "work_order_number": work_order_number,
            "quantity_produced": int(quantity_produced) if quantity_produced else None,
            "time_taken": float(time_taken) if time_taken else None,
        }

        scores = {field: (0.75 if value is not None else 0.0) for field, value in extracted.items()}
        scores["overall"] = sum(scores.values()) / len(scores) if scores else 0.0
        logger.info("Regex extraction with confidence: %.2f%%", scores.get("overall", 0.0) * 100)
        return extracted, scores

    def _normalize_extracted_data(self, data: Dict) -> Dict[str, Any]:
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

        try:
            if normalized["serial_number"] is not None:
                s = str(normalized["serial_number"]).strip()
                if re.fullmatch(r"[0-9]+(\.[0-9]+)?", s):
                    normalized["serial_number"] = int(float(s))
                else:
                    normalized["serial_number"] = s
        except (ValueError, TypeError):
            normalized["serial_number"] = None

        try:
            if normalized["quantity_produced"] is not None:
                normalized["quantity_produced"] = int(float(str(normalized["quantity_produced"])))
        except (ValueError, TypeError):
            normalized["quantity_produced"] = None

        try:
            if normalized["time_taken"] is not None:
                normalized["time_taken"] = float(str(normalized["time_taken"]))
        except (ValueError, TypeError):
            normalized["time_taken"] = None

        return normalized

    def _calculate_confidence_scores(self, extracted_data: Dict, ocr_text: str) -> Dict[str, float]:
        scores = {}
        ocr_lower = (ocr_text or "").lower()

        for field, value in extracted_data.items():
            if value is None:
                scores[field] = 0.0
            else:
                value_str = str(value).lower()
                scores[field] = 0.90 if value_str in ocr_lower else 0.70

        scores["overall"] = sum(scores.values()) / len(scores) if scores else 0.0
        return scores

    def _fallback_extraction(self) -> Tuple[Dict[str, Any], Dict[str, float]]:
        empty_data = {
            "serial_number": None,
            "date": None,
            "shift": None,
            "employee_number": None,
            "operation_code": None,
            "machine_number": None,
            "work_order_number": None,
            "quantity_produced": None,
            "time_taken": None,
        }
        scores = {key: 0.0 for key in empty_data.keys()}
        scores["overall"] = 0.0
        return empty_data, scores


_llm_service = None


def get_llm_service():
    global _llm_service
    if _llm_service is None:
        _llm_service = LLMExtractionService()
    return _llm_service

