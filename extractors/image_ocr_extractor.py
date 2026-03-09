"""
Image OCR Extractor Module
Extracts text from embedded images in PDFs using PaddleOCR.
"""

import fitz
from paddleocr import PaddleOCR
from PIL import Image
import io
import numpy as np
import re


# Initialize PaddleOCR once
ocr = PaddleOCR(use_angle_cls=True, lang='en')


def extract_images_from_pdf(file_path):
    """
    Main function to extract images from PDF and run OCR.
    
    Pipeline:
    1. Iterate through PDF pages
    2. Detect embedded images
    3. Extract each image
    4. Convert to PIL Image
    5. Run OCR
    6. Clean and return text
    
    Args:
        file_path: Path to PDF file
        
    Returns:
        Extracted text from all images
    """
    doc = fitz.open(file_path)
    extracted_text = ""
    image_count = 0
    
    for page_num, page in enumerate(doc):
        # Get all images on the page
        image_list = page.get_images(full=True)
        
        if not image_list:
            continue
        
        print(f"  Found {len(image_list)} image(s) on page {page_num + 1}")
        
        for img_index, img_info in enumerate(image_list):
            try:
                # Extract image using xref
                xref = img_info[0]
                base_image = doc.extract_image(xref)
                image_bytes = base_image["image"]
                
                # Convert to PIL Image
                image = Image.open(io.BytesIO(image_bytes))
                
                # Skip very small images (likely icons/logos)
                if image.width < 50 or image.height < 50:
                    print(f"    Skipping small image {img_index + 1} ({image.width}x{image.height})")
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
                print(f"    ✗ Error processing image: {e}")
                continue
    
    doc.close()
    
    if image_count > 0:
        print(f"  Total: Extracted text from {image_count} image(s)")
    else:
        print(f"  No text found in embedded images")
    
    return extracted_text


def run_ocr_on_image(image):
    """
    Run PaddleOCR on PIL image.
    
    Args:
        image: PIL Image object
        
    Returns:
        Extracted text string
    """
    try:
        # Convert PIL Image to numpy array
        img_array = np.array(image)
        
        # Run OCR with PaddleOCR
        result = ocr.ocr(img_array, cls=True)
        
        text = ""
        if result and result[0]:
            for line in result[0]:
                if line and len(line) >= 2:
                    detected_text = line[1][0]
                    confidence = line[1][1]
                    
                    # Use lower confidence threshold for better detection
                    if confidence > 0.3:
                        text += detected_text + "\n"
        
        return text
    
    except Exception as e:
        print(f"      OCR error: {e}")
        return ""


def clean_ocr_text(text):
    """
    Clean OCR output to remove noise and format properly.
    
    Removes:
    - Empty lines
    - Special characters
    - OCR noise
    - Very short lines (likely artifacts)
    
    Args:
        text: Raw OCR text
        
    Returns:
        Cleaned text string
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
        line = re.sub(r'[^\w\s\-\+\.,;:()/&%$@#]', '', line)
        
        # Fix multiple spaces
        line = ' '.join(line.split())
        
        if line:
            cleaned_lines.append(line)
    
    # Join with newlines
    cleaned_text = '\n'.join(cleaned_lines)
    
    return cleaned_text


def append_image_text(main_text, image_text):
    """
    Append image OCR text to main text with proper formatting.
    
    Args:
        main_text: Main extracted text
        image_text: Text extracted from images
        
    Returns:
        Combined text
    """
    if not image_text or not image_text.strip():
        return main_text
    
    if not main_text or not main_text.strip():
        return image_text
    
    # Add Projects section header if not present
    combined = main_text.strip()
    
    if "projects" not in combined.lower():
        combined += "\n\nProjects\n\n"
    else:
        combined += "\n\n"
    
    combined += image_text.strip()
    
    return combined


def extract_text_from_image_file(image_path):
    """
    Extract text from standalone image file.
    
    Args:
        image_path: Path to image file
        
    Returns:
        Extracted text
    """
    try:
        image = Image.open(image_path)
        text = run_ocr_on_image(image)
        return clean_ocr_text(text)
    
    except Exception as e:
        print(f"Error processing image file: {e}")
        return ""
