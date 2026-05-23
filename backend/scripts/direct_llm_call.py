import os, sys
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
from app.services.llm_extraction_service import LLMExtractionService

svc = LLMExtractionService()
ocr_text = "Date: 19/05/2026 Shift A Emp. No: BT4710 Machine: MC-730 Work Order: WO123 Quantity: 120 Time Taken: 8"
prompt = svc._build_extraction_prompt(ocr_text)
print('Provider priority:', svc.provider_priority)
print('HF router client:', bool(svc.hf_router_client))
res = svc._try_provider('hf_router', prompt)
print('HF router response:')
print(res)
