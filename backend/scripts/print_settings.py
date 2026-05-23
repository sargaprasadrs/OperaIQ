import os, sys
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
from app.core.config import settings

print('HF_TOKEN=', settings.HF_TOKEN)
print('HUGGING_FACE_API_KEY=', settings.HUGGING_FACE_API_KEY)
print('HF_ROUTER_MODEL=', settings.HF_ROUTER_MODEL)
print('LLM_PROVIDER_PRIORITY=', settings.LLM_PROVIDER_PRIORITY)
