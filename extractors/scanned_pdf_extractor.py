from utils.pdf_to_image import pdf_to_images
from paddleocr import PaddleOCR
import os

# Initialize PaddleOCR
ocr = PaddleOCR(use_angle_cls=True, lang='en')


def extract_text_from_scanned_pdf(pdf_path):
    """
    Extract text from scanned PDF using PaddleOCR.
    Converts PDF pages to images and runs OCR.
    """
    images = pdf_to_images(pdf_path)
    text = ""
    
    try:
        for image_path in images:
            try:
                # Run PaddleOCR
                result = ocr.ocr(image_path, cls=True)
                
                if result and result[0]:
                    for line in result[0]:
                        if line and len(line) >= 2:
                            text += line[1][0] + "\n"
                    text += "\n"
                
                # Clean up temp image
                if os.path.exists(image_path):
                    os.remove(image_path)
            
            except Exception as e:
                print(f"OCR error on {image_path}: {e}")
                continue
    
    finally:
        # Clean up any remaining temp files
        for image_path in images:
            if os.path.exists(image_path):
                try:
                    os.remove(image_path)
                except:
                    pass
    
    return text