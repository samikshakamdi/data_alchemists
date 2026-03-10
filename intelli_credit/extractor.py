import pdfplumber
import pytesseract
from PIL import Image
import io
import re
from utils import clean_text, extract_number

def extract_text_from_pdf(file_bytes, max_pages=15, use_ocr=True):
    """Extract text from PDF using pdfplumber with Tesseract OCR fallback."""
    full_text = ""
    try:
        with pdfplumber.open(io.BytesIO(file_bytes)) as pdf:
            pages_to_process = pdf.pages[:max_pages]
            for page in pages_to_process:
                text = page.extract_text()
                if text:
                    full_text += text + "\n"
                elif use_ocr:
                    # OCR fallback for scanned pages
                    try:
                        im = page.to_image(resolution=150).original # Lowered resolution for speed
                        ocr_text = pytesseract.image_to_string(im)
                        full_text += ocr_text + "\n"
                    except Exception as e:
                        print(f"OCR failed for page: {e}")
    except Exception as e:
         print(f"PDF Parsing failed: {e}")
         return ""
    
    return clean_text(full_text)

def extract_financials(text):
    """
    Extract key financial metrics using regex tuned for Indian ARs.
    Returns 'Not Found' if missing to avoid fake static output.
    """
    financials = {
        "Revenue": "Not Found",
        "EBITDA": "Not Found",
        "Profit After Tax (PAT)": "Not Found",
        "Total Debt": "Not Found",
        "Interest Expense": "Not Found",
        "Net Worth": "Not Found"
    }

    print("\n--- Starting Financial Extraction ---")
    
    # We use a non-greedy catch-all to scan forward up to 100 chars
    # We look for an optional currency symbol prefix, then the core figure, then optional scale postfix
    patterns = {
        "Revenue": r'(?i)(?:revenue from operations|total income|turnover|revenue)(?:[^\d]{0,80}?)(?:₹\s*|rs\.?\s*)?([-+]?\d[\d,]*\.?\d*\s*(?:crores?|crs?|lakhs?|lacs?|millions?|m|k)?)',
        "EBITDA": r'(?i)(?:ebitda|operating profit)(?:[^\d]{0,80}?)(?:₹\s*|rs\.?\s*)?([-+]?\d[\d,]*\.?\d*\s*(?:crores?|crs?|lakhs?|lacs?|millions?|m|k)?)',
        "Profit After Tax (PAT)": r'(?i)(?:profit after tax|net profit|pat|net income)(?:[^\d]{0,80}?)(?:₹\s*|rs\.?\s*)?([-+]?\d[\d,]*\.?\d*\s*(?:crores?|crs?|lakhs?|lacs?|millions?|m|k)?)',
        "Total Debt": r'(?i)(?:total borrowings|total debt|long term borrowings|short term debt|borrowings)(?:[^\d]{0,80}?)(?:₹\s*|rs\.?\s*)?([-+]?\d[\d,]*\.?\d*\s*(?:crores?|crs?|lakhs?|lacs?|millions?|m|k)?)',
        "Interest Expense": r'(?i)(?:finance costs|interest expense)(?:[^\d]{0,80}?)(?:₹\s*|rs\.?\s*)?([-+]?\d[\d,]*\.?\d*\s*(?:crores?|crs?|lakhs?|lacs?|millions?|m|k)?)',
        "Net Worth": r'(?i)(?:total equity|net worth|shareholders funds|equity)(?:[^\d]{0,80}?)(?:₹\s*|rs\.?\s*)?([-+]?\d[\d,]*\.?\d*\s*(?:crores?|crs?|lakhs?|lacs?|millions?|m|k)?)'
    }

    for metric, pattern in patterns.items():
        match = re.search(pattern, text)
        if match:
            raw_string = match.group(0)
            target_str = match.group(1)
            extracted_num = extract_number(target_str)
            print(f"DEBUG [{metric}]: Matched RegExp -> '{raw_string[:100]}...'")
            print(f"DEBUG [{metric}]: Raw Target -> '{target_str}' | Parsed -> {extracted_num}")
            if extracted_num is not None:
                financials[metric] = extracted_num
        else:
             print(f"DEBUG [{metric}]: No match found in text.")

    return financials
