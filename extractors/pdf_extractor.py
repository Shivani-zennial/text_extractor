import pdfplumber

def extract_pdf_text(file_path):
    """
    Basic PDF text extraction using pdfplumber.
    Fallback method for simple text extraction.
    """
    text = ""
    
    try:
        with pdfplumber.open(file_path) as pdf:
            for page in pdf.pages:
                page_text = page.extract_text()
                if page_text:
                    text += page_text + "\n\n"
    except Exception as e:
        print(f"PDF extraction error: {e}")
    
    return text