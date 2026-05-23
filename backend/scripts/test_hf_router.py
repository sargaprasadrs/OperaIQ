import os
from dotenv import load_dotenv
from openai import OpenAI

# Load .env from backend directory
load_dotenv(dotenv_path=os.path.join(os.path.dirname(__file__), '..', '.env'))

client = OpenAI(
    base_url=os.environ.get('HF_ROUTER_BASE_URL', 'https://router.huggingface.co/v1'),
    api_key=os.environ.get('HF_TOKEN')
)

prompt = "Extract manufacturing operational data and return ONLY valid JSON.\n\nOCR TEXT:\nDate: 19/05/2026 Shift A Emp. No: BT4710 Machine: MC-730 Work Order: WO123 Quantity: 120 Time Taken: 8\n\nReturn JSON with fields: serial_number,date,shift,employee_number,operation_code,machine_number,work_order_number,quantity_produced,time_taken"

try:
    completion = client.chat.completions.create(
        model=os.environ.get('HF_ROUTER_MODEL'),
        messages=[{"role":"user","content":prompt}],
        max_tokens=500,
        temperature=0.1
    )
    print('RAW_COMPLETION:', completion)
    if completion.choices:
        msg = completion.choices[0].message
        # print message content safely
        content = getattr(msg, 'content', None)
        print('MESSAGE_CONTENT:', content)
except Exception as e:
    print('ERROR', e)
