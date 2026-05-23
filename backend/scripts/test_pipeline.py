from PIL import Image, ImageDraw
import asyncio
import sys, os

# Ensure project root (backend/) is on sys.path so `app` package imports work
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from app.services.ocr_service import get_ocr_service
from app.services.llm_extraction_service import get_llm_service

async def main():
    # Create a simple test image with known fields
    img = Image.new('RGB', (1200, 120), color='white')
    d = ImageDraw.Draw(img)
    text = (
        "Sl.No: 1  Date: 19/05/2026  Shift: A  Emp. No: BT4710  "
        "Machine: MC-730  Work Order: WO123  Quantity: 120  Time Taken: 8"
    )
    d.text((10, 10), text, fill='black')
    img_path = 'test_ocr_image.png'
    img.save(img_path)

    ocr = get_ocr_service()
    llm = get_llm_service()

    print('Running OCR...')
    ocr_text, ocr_data = await ocr.extract_text(img_path)
    print('\n--- OCR TEXT ---\n')
    print(ocr_text)
    print('\n--- OCR METADATA ---\n')
    print(ocr_data)

    print('\nRunning LLM extraction (or regex fallback)...')
    extracted, scores = await llm.extract_structured_data(ocr_text)
    print('\n--- EXTRACTED DATA ---\n')
    print(extracted)
    print('\n--- CONFIDENCE SCORES ---\n')
    print(scores)

if __name__ == '__main__':
    asyncio.run(main())
