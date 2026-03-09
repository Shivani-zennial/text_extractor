import os
import sys

# Suppress PaddleOCR logging
os.environ['FLAGS_allocator_strategy'] = 'auto_growth'
os.environ['GLOG_minloglevel'] = '2'
os.environ['PADDLE_PDX_DISABLE_MODEL_SOURCE_CHECK'] = 'True'

from utils.file_detector import detect_file_type
from processors.pdf_processor import process_pdf
from extractors.docx_extractor import extract_docx_text
from extractors.txt_extractor import extract_txt_text
from processors.image_processor import process_image
from utils.text_cleaner import clean_text

print("Resume Parser Initialized!")
print("=" * 60)


def extract_resume_text(file_path):
    """
    Unified extraction pipeline for all resume formats.
    Supports: PDF, DOCX, TXT, Images, Scanned PDFs
    """
    print(f"\nProcessing: {file_path}")
    print("-" * 60)
    
    file_type = detect_file_type(file_path)
    print(f"Detected file type: {file_type.upper()}")

    if file_type == "pdf":
        # Handles: single column, two column, colored, scanned, with tables, embedded images
        text = process_pdf(file_path)

    elif file_type == "docx":
        print("Extracting DOCX content...")
        text = extract_docx_text(file_path)

    elif file_type == "txt":
        print("Reading TXT file...")
        text = extract_txt_text(file_path)

    elif file_type == "image":
        # Handles: PNG, JPG, JPEG, BMP, TIFF, GIF
        text = process_image(file_path)

    else:
        print(f"\nUnsupported file format: {file_type}")
        print("Supported formats: PDF, DOCX, TXT, Images (PNG, JPG, JPEG, BMP, TIFF, GIF)")
        return None

    # Clean and normalize text
    print("Cleaning and normalizing text...")
    text = clean_text(text)

    return text


def is_resume(text):
    """
    Validate if extracted text is a resume.
    """
    resume_keywords = [
        "education",
        "experience",
        "skills",
        "projects",
        "internship",
        "summary",
        "contact",
        "objective",
        "work",
        "employment",
        "qualification",
        "profile",
        "career",
        "professional"
    ]

    text_lower = text.lower()

    keyword_count = sum(1 for word in resume_keywords if word in text_lower)
    
    # Require at least 2 resume keywords
    return keyword_count >= 2


if __name__ == "__main__":
    print("\n" + "=" * 60)
    print("RESUME TEXT EXTRACTION SYSTEM")
    print("=" * 60)
    
    file_path = input("\nEnter resume file path: ").strip().strip('"').strip("'")

    if not file_path:
        print("No file path provided!")
        exit()

    text = extract_resume_text(file_path)

    if text is None:
        exit()

    print("\n" + "=" * 60)
    print("VALIDATION")
    print("=" * 60)

    if not is_resume(text):
        print("\n⚠ Warning: This file may not be a resume")
        print("Extracted text does not contain typical resume keywords.")
    else:
        print("\n✓ Resume detected successfully!")

    print("\n" + "=" * 60)
    print("EXTRACTED TEXT")
    print("=" * 60)
    print()
    print(text)
    print()
    print("=" * 60)
    print(f"Total characters extracted: {len(text)}")
    print("=" * 60)