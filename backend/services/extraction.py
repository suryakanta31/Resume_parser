import os
import pdfplumber
import docx
import pytesseract
from pdf2image import convert_from_path
import shutil

# Check if poppler is installed/in path (required for pdf2image)
# Windows users might need to add poppler/bin to PATH explicitly if not handled by installer
# For now, we assume it's set up or we try gently.

from typing import Tuple

def extract_text(file_path: str) -> Tuple[str, int]:
    file_extension = os.path.splitext(file_path)[1].lower()
    
    if file_extension == ".pdf":
        return extract_from_pdf(file_path)
    elif file_extension == ".docx":
        return extract_from_docx(file_path)
    else:
        raise ValueError(f"Unsupported file format: {file_extension}")

def extract_from_pdf(file_path: str) -> Tuple[str, int]:
    text = ""
    page_count = 0
    try:
        # 1. Try Standard Text Extraction (pdfplumber)
        with pdfplumber.open(file_path) as pdf:
            page_count = len(pdf.pages)
            for page in pdf.pages:
                page_text = page.extract_text()
                if page_text:
                    text += page_text + "\n"
        
        text = clean_text(text)
        
        # 2. Heuristic: If text is empty or too short, it's likely a scanned PDF
        if len(text) < 50:
            print(f"Text too short ({len(text)} chars). Attempting OCR for {file_path}...")
            return extract_with_ocr(file_path)
            
    except Exception as e:
        print(f"Error extracting PDF: {e}")
        # Try OCR as fallback if pdfplumber failed completely
        try:
             return extract_with_ocr(file_path)
        except Exception as ocr_e:
             print(f"OCR also failed: {ocr_e}")

    return clean_text(text), page_count

def extract_with_ocr(file_path: str) -> Tuple[str, int]:
    """
    Converts PDF pages to images and runs Tesseract OCR.
    Requires 'poppler-utils' and 'tesseract-ocr' installed on the system.
    """
    text = ""
    page_count = 0
    try:
        # Convert PDF to images
        # Convert PDF to images
        
        # Check if poppler and tesseract are callable (basic check)
        import shutil
        if not shutil.which("pdftoppm") and not shutil.which("pdfinfo"):
             print("Poppler not found. Skipping OCR.")
             return clean_text(text), page_count
        
        # poppler_path arg might be needed on Windows if not in PATH
        # images = convert_from_path(file_path, poppler_path=r'C:\Program Files\poppler-xx\bin') 
        images = convert_from_path(file_path)
        page_count = len(images)
        
        for i, image in enumerate(images):
            # Extract text from image
            page_text = pytesseract.image_to_string(image)
            text += page_text + "\n"
            
    except Exception as e:
        print(f"OCR Error: {e}")
        # Hint for user
        if "poppler" in str(e).lower() or "tesseract" in str(e).lower():
            print("Ensure Tesseract OCR and Poppler are installed and added to System PATH.")
        raise e
        
    return clean_text(text), page_count

def extract_from_docx(file_path: str) -> Tuple[str, int]:
    text = ""
    page_count = 1 # DOCX doesn't have fixed pages, defaulting to 1
    try:
        doc = docx.Document(file_path)
        # Rudimentary page estimate (e.g. 500 words per page)
        # But for now 1 is safe/standard for flow compatibility
        for para in doc.paragraphs:
            text += para.text + "\n"
    except Exception as e:
        print(f"Error extracting DOCX: {e}")
    return clean_text(text), page_count

def clean_text(text: str) -> str:
    """
    Preprocessing:
    - Remove multiple whitespaces
    - Normalize line breaks
    - Remove non-printable characters
    """
    import re
    
    if not text:
        return ""

    # Replace PDF artifacts (cid:127) is common for bullets
    text = text.replace("(cid:127)", " • ")
    text = text.replace("(cid:129)", " • ")
    text = text.replace("•", " • ") # Ensure spaces around existing bullets
    
    # Remove common Header/Footer noise
    # "Resume Details – Page 1 1"
    text = re.sub(r'Resume Details\s*–\s*Page\s*\d+(\s+\d+)?', '', text, flags=re.IGNORECASE)
    # "Page 1 of 3"
    text = re.sub(r'Page\s+\d+\s+of\s+\d+', '', text, flags=re.IGNORECASE)
    # "Page 1" on its own line
    text = re.sub(r'^\s*Page\s+\d+\s*$', '', text, flags=re.IGNORECASE | re.MULTILINE)
    # Stray numbers on their own line (often page numbers)
    text = re.sub(r'^\s*\d+\s*$', '', text, flags=re.MULTILINE)
    # "Page X" at start of line followed by text (capture and remove the Page X part)
    # e.g., "Page 1 Senior Software Engineer" -> "Senior Software Engineer"
    text = re.sub(r'^\s*Page\s+\d+\s+', '', text, flags=re.IGNORECASE | re.MULTILINE)
    # "1 Senior Software Engineer" - this is risky if it's "1 year experience", but "1 Senior..." at start of line is likely a page artifact merging.
    # To be safe, we only remove if it looks like a detached number, but the user's case is specifically "1 Senior...".
    # I will be conservative: remove single digit at start of line if followed by Capital letter
    text = re.sub(r'^\s*\d+\s+([A-Z])', r'\1', text, flags=re.MULTILINE)
    
    # Replace multiple spaces with single space
    text = re.sub(r'[ \t]+', ' ', text)
    
    # Replace multiple newlines with double newline (to preserve paragraphs)
    text = re.sub(r'\n\s*\n', '\n\n', text)
    
    return text.strip()
