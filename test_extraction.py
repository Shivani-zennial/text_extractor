"""
Test script for resume extraction pipeline.
Tests individual components and the full pipeline.
"""

import os
import sys

# Suppress PaddleOCR logging
os.environ['FLAGS_allocator_strategy'] = 'auto_growth'
os.environ['GLOG_minloglevel'] = '2'
os.environ['PADDLE_PDX_DISABLE_MODEL_SOURCE_CHECK'] = 'True'

from extractors.layout_reconstructor import detect_and_reconstruct_layout, detect_column_count
from extractors.table_extractor import extract_tables_from_pdf, has_tables
from extractors.image_extractor_ocr import extract_images_from_pdf
from processors.pdf_processor import process_pdf
from utils.text_cleaner import clean_text


def test_layout_detection(pdf_path):
    """Test multi-column layout detection"""
    print("\n" + "="*60)
    print("Testing Layout Detection")
    print("="*60)
    
    try:
        text = detect_and_reconstruct_layout(pdf_path)
        print(f"✓ Layout extraction successful")
        print(f"  Extracted {len(text)} characters")
        print(f"\nFirst 200 characters:")
        print(text[:200])
        return True
    except Exception as e:
        print(f"✗ Layout extraction failed: {e}")
        return False


def test_table_extraction(pdf_path):
    """Test table extraction"""
    print("\n" + "="*60)
    print("Testing Table Extraction")
    print("="*60)
    
    try:
        has_table = has_tables(pdf_path)
        print(f"  Has tables: {has_table}")
        
        if has_table:
            text = extract_tables_from_pdf(pdf_path)
            print(f"✓ Table extraction successful")
            print(f"  Extracted {len(text)} characters")
            print(f"\nFirst 200 characters:")
            print(text[:200])
        else:
            print("  No tables detected")
        return True
    except Exception as e:
        print(f"✗ Table extraction failed: {e}")
        return False


def test_image_extraction(pdf_path):
    """Test embedded image OCR"""
    print("\n" + "="*60)
    print("Testing Image Extraction")
    print("="*60)
    
    try:
        text = extract_images_from_pdf(pdf_path)
        if text.strip():
            print(f"✓ Image extraction successful")
            print(f"  Extracted {len(text)} characters")
            print(f"\nFirst 200 characters:")
            print(text[:200])
        else:
            print("  No images with text found")
        return True
    except Exception as e:
        print(f"✗ Image extraction failed: {e}")
        return False


def test_full_pipeline(pdf_path):
    """Test complete extraction pipeline"""
    print("\n" + "="*60)
    print("Testing Full Pipeline")
    print("="*60)
    
    try:
        text = process_pdf(pdf_path)
        cleaned_text = clean_text(text)
        
        print(f"✓ Full pipeline successful")
        print(f"  Raw text: {len(text)} characters")
        print(f"  Cleaned text: {len(cleaned_text)} characters")
        print(f"\nFirst 500 characters:")
        print(cleaned_text[:500])
        return True
    except Exception as e:
        print(f"✗ Full pipeline failed: {e}")
        return False


def run_tests(pdf_path):
    """Run all tests"""
    print("\n" + "="*60)
    print("RESUME EXTRACTION PIPELINE TESTS")
    print("="*60)
    print(f"Testing file: {pdf_path}")
    
    if not os.path.exists(pdf_path):
        print(f"\n✗ File not found: {pdf_path}")
        return
    
    results = []
    
    results.append(("Layout Detection", test_layout_detection(pdf_path)))
    results.append(("Table Extraction", test_table_extraction(pdf_path)))
    results.append(("Image Extraction", test_image_extraction(pdf_path)))
    results.append(("Full Pipeline", test_full_pipeline(pdf_path)))
    
    # Summary
    print("\n" + "="*60)
    print("TEST SUMMARY")
    print("="*60)
    
    for test_name, result in results:
        status = "✓ PASS" if result else "✗ FAIL"
        print(f"{test_name:.<40} {status}")
    
    passed = sum(1 for _, result in results if result)
    total = len(results)
    print(f"\nTotal: {passed}/{total} tests passed")


if __name__ == "__main__":
    import sys
    
    if len(sys.argv) > 1:
        pdf_path = sys.argv[1]
    else:
        pdf_path = input("Enter PDF file path to test: ").strip().strip('"').strip("'")
    
    run_tests(pdf_path)
