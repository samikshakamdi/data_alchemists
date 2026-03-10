import re

def clean_text(text):
    """Clean extracted text from PDF."""
    if not text:
        return ""
    text = re.sub(r'\s+', ' ', text)
    return text.strip()

def extract_number(text_snippet):
    """Extract a number from a text snippet, handling commas, decimals, and scale units."""
    if not text_snippet:
        return None
        
    lower_snippet = text_snippet.lower()
    multiplier = 1.0 # Default is Crores
    
    # Check for unit scaling
    if 'lakh' in lower_snippet or 'lac' in lower_snippet:
        multiplier = 0.01
    elif 'million' in lower_snippet or 'm' in lower_snippet:
        multiplier = 0.1
    elif 'k' in lower_snippet:
        multiplier = 0.0001
        
    match = re.search(r'[-+]?\d[\d,]*\.?\d*', text_snippet)
    if match:
        num = float(match.group().replace(',', ''))
        return round(num * multiplier, 2)
    return None

def format_currency(value):
    """Format a number to an Indian currency string (Crores)."""
    if value is None or value == "Not Found":
        return "Not Found"
    return f"₹ {value:,.2f} Cr"
