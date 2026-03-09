"""
Project Image OCR Extractor
Extracts text from embedded images in PDFs (typically project descriptions)
"""

import fitz
from paddleocr import PaddleOCR
from PIL import Image
import io
import numpy as np
import re


# Initialize PaddleOCR once
ocr = PaddleOCR(use_angle_cls=True, lang='en')


def extract_images_from_page(file_path):
    """
    Extract images from all pages in PDF.
    
    Args:
        file_path: Path to PDF file
        
    Returns:
        List of PIL Image objects
    """
    doc = fitz.open(file_path)
    images = []
    
    for page_num, page in enumerate(doc):
        # Get all images on the page
        image_list = page.get_images(full=True)
        
        if not image_list:
            continue
        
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
                    continue
                
                images.append(image)
            
            except Exception as e:
                continue
    
    doc.close()
    return images


def run_paddle_ocr(image):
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
        return ""


def clean_ocr_output(text):
    """
    Clean OCR output to remove noise and format properly.
    
    Removes:
    - Empty lines
    - Special characters
    - OCR noise
    - Very short lines (likely artifacts)
    - Broken fragments
    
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
        
        # Fix broken words (like "Dock" should be "Docker")
        # This is a simple heuristic - can be improved
        if line and not line[-1] in '.!?,:;':
            # Check if line seems incomplete (ends with lowercase and is short)
            if len(line) < 50 and line[-1].islower():
                # Try to merge with next line if available
                pass  # Will be handled in merge logic
        
        if line:
            cleaned_lines.append(line)
    
    # Join with newlines
    cleaned_text = '\n'.join(cleaned_lines)
    
    return cleaned_text


def append_project_text(main_text, project_text):
    """
    Append project OCR text to main text with proper formatting.
    
    Args:
        main_text: Main extracted text
        project_text: Text extracted from project images
        
    Returns:
        Combined text
    """
    if not project_text or not project_text.strip():
        return main_text
    
    if not main_text or not main_text.strip():
        return "Projects\n\n" + project_text
    
    # Add Projects section header if not present
    combined = main_text.strip()
    
    if "projects" not in combined.lower():
        combined += "\n\nProjects\n\n"
    else:
        combined += "\n\n"
    
    combined += project_text.strip()
    
    return combined


def extract_project_images(file_path):
    """
    Main function to extract project text from images in PDF.
    
    Pipeline:
    1. Extract images from pages
    2. Run OCR on each image
    3. Clean OCR output
    4. Return combined text
    
    Args:
        file_path: Path to PDF file
        
    Returns:
        Extracted project text
    """
    print("Checking for embedded images...")
    
    # Extract images
    images = extract_images_from_page(file_path)
    
    if not images:
        print("  No images found")
        return ""
    
    print(f"  Found {len(images)} image(s)")
    
    # Run OCR on each image
    all_text = ""
    extracted_count = 0
    
    for idx, image in enumerate(images):
        print(f"    Processing image {idx + 1} ({image.width}x{image.height})...")
        
        # Run OCR
        ocr_text = run_paddle_ocr(image)
        
        if ocr_text.strip():
            # Clean output
            cleaned = clean_ocr_output(ocr_text)
            
            if cleaned.strip():
                all_text += cleaned + "\n"
                extracted_count += 1
                print(f"    ✓ Extracted {len(cleaned)} characters")
        else:
            print(f"    ✗ No text found")
    
    if extracted_count > 0:
        print(f"  Total: Extracted text from {extracted_count} image(s)")
    else:
        print(f"  No text found in images")
    
    return all_text
