import io
from typing import Optional
from PIL import Image
import pytesseract
from PyPDF2 import PdfReader


async def extract_text_from_image(image_path: str) -> str:
    """Extract text from an image using Tesseract OCR."""
    try:
        image = Image.open(image_path)
        text = pytesseract.image_to_string(image)
        return text.strip()
    except Exception as e:
        raise Exception(f"Failed to extract text from image: {str(e)}")


async def extract_text_from_pdf(pdf_path: str) -> str:
    """Extract text from a PDF file."""
    try:
        reader = PdfReader(pdf_path)
        text_parts = []

        for page in reader.pages:
            page_text = page.extract_text()
            if page_text:
                text_parts.append(page_text)

        extracted_text = "\n".join(text_parts).strip()

        # If no text extracted (scanned PDF), try OCR
        if not extracted_text:
            # For scanned PDFs, we'd need pdf2image + pytesseract
            # This is a simplified version - full implementation would convert PDF to images
            extracted_text = "[Scanned PDF - OCR extraction needed]"

        return extracted_text
    except Exception as e:
        raise Exception(f"Failed to extract text from PDF: {str(e)}")


async def extract_text(file_path: str, file_type: str) -> str:
    """Extract text from a file based on its type."""
    if file_type == "pdf":
        return await extract_text_from_pdf(file_path)
    elif file_type in ["png", "jpg", "jpeg"]:
        return await extract_text_from_image(file_path)
    else:
        raise ValueError(f"Unsupported file type: {file_type}")
