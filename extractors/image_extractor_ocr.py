import fitz
from paddleocr import PaddleOCR
from PIL import Image
import io
import numpy as np
import re

# Initialize PaddleOCR
ocr = PaddleOCR(use_angle_cls=True, lang='en')


def extract_images_from_pdf(file_path):
    """
    Detect and extract embedded images from PDF.
    Run OCR on images and return detected text.
    """
    doc = fitz.open(file_path)
    extracted_text = ""
    image_count = 0
    
    for page_num, page in enumerate(doc):
        # Get images from page
        image_list = page.get_images(full=True)
        
        if not image_list:
            continue
        
        print(f"  Found {len(image_list)} image(s) on page {page_num + 1}")
        
        for img_index, img_info in enumerate(image_list):
            try:
                xref = img_info[0]
                base_image = doc.extract_image(xref)
                image_bytes = base_image["image"]
                
                # Convert to PIL Image
                image = Image.open(io.BytesIO(image_bytes))
                
                # Skip very small images (likely icons/logos)
                if image.width < 50 or image.height < 50:
                    continue
                
                print(f"    Processing image {img_index + 1} ({image.width}x{image.height})...")
                
                # Run OCR on image
                image_text = run_ocr_on_image(image)
                
                if image_text.strip():
                    # Clean OCR output
                    cleaned_text = clean_ocr_text(image_text)
                    
                    if cleaned_text.strip():
                        extracted_text += cleaned_text + "\n"
                        image_count += 1
                        print(f"    ✓ Extracted {len(cleaned_text)} characters")
                else:
                    print(f"    ✗ No text found")
            
            except Exception as e:
                print(f"    ✗ Error: {e}")
                continue
    
    doc.close()
    
    if image_count > 0:
        print(f"  Total: Extracted text from {image_count} image(s)")
    else:
        print(f"  No text found in embedded images")
    
    return extracted_text


def run_ocr_on_image(image):
    """
    Run PaddleOCR on PIL image and return extracted text.
    """
    try:
        # Convert to numpy array
        img_array = np.array(image)
        
        # Run OCR
        result = ocr.ocr(img_array, cls=True)
        
        text = ""
        if result and result[0]:
            for line in result[0]:
                if line and len(line) >= 2:
                    detected_text = line[1][0]
                    confidence = line[1][1]
                    
                    # Lower confidence threshold for better detection
                    if confidence > 0.3:
                        text += detected_text + "\n"
        
        return text
    
    except Exception as e:
        print(f"      OCR error: {e}")
        return ""


def clean_ocr_text(text):
    """
    Clean OCR output:
    - Remove empty lines
    - Remove special characters
    - Remove OCR noise
    - Fix spacing
    """
    if not text:
        return ""
    
    lines = text.split('\n')
    cleaned_lines = []
    
    for line in lines:
        # Strip whitespace
        line = line.strip()
        
        # Skip empty lines
        if not line:
            continue
        
        # Remove lines with only special characters
        if re.match(r'^[^a-zA-Z0-9]+$', line):
            continue
        
        # Remove lines that are too short (likely noise)
        if len(line) < 3:
            continue
        
        # Remove excessive special characters
        # Keep alphanumeric, spaces, and common punctuation
        line = re.sub(r'[^\w\s\-\+\.,;:()/&%$@]', '', line)
        
        # Fix multiple spaces
        line = ' '.join(line.split())
        
        if line:
            cleaned_lines.append(line)
    
    # Join with newlines
    cleaned_text = '\n'.join(cleaned_lines)
    
    return cleaned_text


def extract_text_from_image_file(image_path):
    """
    Extract text from image file using PaddleOCR.
    """
    try:
        image = Image.open(image_path)
        text = run_ocr_on_image(image)
        return clean_ocr_text(text)
    
    except Exception as e:
        print(f"Error processing image file: {e}")
        return ""
