"""
Example usage of the resume extraction pipeline.
Demonstrates various use cases and features.
"""

import os
import sys

# Suppress PaddleOCR logging
os.environ['FLAGS_allocator_strategy'] = 'auto_growth'
os.environ['GLOG_minloglevel'] = '2'
os.environ['PADDLE_PDX_DISABLE_MODEL_SOURCE_CHECK'] = 'True'

from main import extract_resume_text, is_resume
from extractors.layout_reconstructor import detect_and_reconstruct_layout
from extractors.table_extractor import extract_tables_from_pdf, has_tables
from extractors.project_image_ocr import extract_project_images
from utils.text_cleaner import clean_text
import fitz


def example_1_basic_extraction():
    """Example 1: Basic resume extraction"""
    print("\n" + "="*60)
    print("EXAMPLE 1: Basic Resume Extraction")
    print("="*60)
    
    file_path = input("Enter resume file path: ").strip().strip('"').strip("'")
    
    if not os.path.exists(file_path):
        print(f"File not found: {file_path}")
        return
    
    # Extract text
    text = extract_resume_text(file_path)
    
    if text:
        print(f"\n✓ Extracted {len(text)} characters")
        print("\nFirst 300 characters:")
        print(text[:300])


def example_2_validate_resume():
    """Example 2: Extract and validate resume"""
    print("\n" + "="*60)
    print("EXAMPLE 2: Extract and Validate Resume")
    print("="*60)
    
    file_path = input("Enter file path: ").strip().strip('"').strip("'")
    
    if not os.path.exists(file_path):
        print(f"File not found: {file_path}")
        return
    
    text = extract_resume_text(file_path)
    
    if text:
        if is_resume(text):
            print("\n✓ Valid resume detected!")
            print(f"  Length: {len(text)} characters")
            print(f"  Lines: {len(text.splitlines())}")
        else:
            print("\n⚠ Warning: May not be a resume")


def example_3_extract_tables_only():
    """Example 3: Extract only tables from PDF"""
    print("\n" + "="*60)
    print("EXAMPLE 3: Extract Tables Only")
    print("="*60)
    
    file_path = input("Enter PDF file path: ").strip().strip('"').strip("'")
    
    if not os.path.exists(file_path):
        print(f"File not found: {file_path}")
        return
    
    if not file_path.lower().endswith('.pdf'):
        print("This example requires a PDF file")
        return
    
    # Check for tables
    if has_tables(file_path):
        print("\n✓ Tables detected!")
        
        # Extract tables
        table_text = extract_tables_from_pdf(file_path)
        print("\nExtracted table content:")
        print("-" * 60)
        print(table_text)
    else:
        print("\n✗ No tables found in PDF")


def example_4_batch_processing():
    """Example 4: Batch process multiple resumes"""
    print("\n" + "="*60)
    print("EXAMPLE 4: Batch Process Resumes")
    print("="*60)
    
    folder_path = input("Enter folder path containing resumes: ").strip().strip('"').strip("'")
    
    if not os.path.exists(folder_path):
        print(f"Folder not found: {folder_path}")
        return
    
    # Get all PDF files
    pdf_files = [f for f in os.listdir(folder_path) if f.lower().endswith('.pdf')]
    
    if not pdf_files:
        print("No PDF files found in folder")
        return
    
    print(f"\nFound {len(pdf_files)} PDF files")
    print("Processing...")
    
    results = []
    for filename in pdf_files:
        file_path = os.path.join(folder_path, filename)
        
        try:
            text = extract_resume_text(file_path)
            is_valid = is_resume(text) if text else False
            
            results.append({
                'filename': filename,
                'success': text is not None,
                'is_resume': is_valid,
                'length': len(text) if text else 0
            })
            
            print(f"  ✓ {filename}")
        
        except Exception as e:
            results.append({
                'filename': filename,
                'success': False,
                'error': str(e)
            })
            print(f"  ✗ {filename}: {e}")
    
    # Summary
    print("\n" + "-"*60)
    print("SUMMARY")
    print("-"*60)
    
    successful = sum(1 for r in results if r['success'])
    valid_resumes = sum(1 for r in results if r.get('is_resume', False))
    
    print(f"Total files: {len(results)}")
    print(f"Successfully processed: {successful}")
    print(f"Valid resumes: {valid_resumes}")


def example_5_save_to_file():
    """Example 5: Extract and save to text file"""
    print("\n" + "="*60)
    print("EXAMPLE 5: Extract and Save to File")
    print("="*60)
    
    file_path = input("Enter resume file path: ").strip().strip('"').strip("'")
    
    if not os.path.exists(file_path):
        print(f"File not found: {file_path}")
        return
    
    # Extract text
    text = extract_resume_text(file_path)
    
    if text:
        # Generate output filename
        base_name = os.path.splitext(file_path)[0]
        output_path = base_name + "_extracted.txt"
        
        # Save to file
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(text)
        
        print(f"\n✓ Text saved to: {output_path}")
        print(f"  Characters: {len(text)}")
        print(f"  Lines: {len(text.splitlines())}")


def example_6_multi_column_detection():
    """Example 6: Detect and extract multi-column layouts"""
    print("\n" + "="*60)
    print("EXAMPLE 6: Multi-Column Layout Detection")
    print("="*60)
    
    file_path = input("Enter PDF file path: ").strip().strip('"').strip("'")
    
    if not os.path.exists(file_path):
        print(f"File not found: {file_path}")
        return
    
    if not file_path.lower().endswith('.pdf'):
        print("This example requires a PDF file")
        return
    
    print("\nAnalyzing layout...")
    
    # Detect columns
    doc = fitz.open(file_path)
    page = doc[0]  # First page
    blocks = page.get_text("blocks")
    
    # Simple column detection
    page_width = page.rect.width
    x_centers = [(b[0] + b[2]) / 2 for b in blocks if b[4].strip()]
    
    left_count = sum(1 for x in x_centers if x < page_width / 2)
    right_count = sum(1 for x in x_centers if x >= page_width / 2)
    
    if left_count >= 2 and right_count >= 2:
        print("✓ Two-column layout detected!")
    else:
        print("✓ Single-column layout detected")
    
    doc.close()
    
    # Extract with layout awareness
    print("\nExtracting with layout reconstruction...")
    text = detect_and_reconstruct_layout(file_path)
    
    print(f"\n✓ Extracted {len(text)} characters")
    print("\nFirst 400 characters:")
    print(text[:400])


def example_7_extract_images():
    """Example 7: Extract text from embedded images"""
    print("\n" + "="*60)
    print("EXAMPLE 7: Extract Text from Embedded Images")
    print("="*60)
    
    file_path = input("Enter PDF file path: ").strip().strip('"').strip("'")
    
    if not os.path.exists(file_path):
        print(f"File not found: {file_path}")
        return
    
    if not file_path.lower().endswith('.pdf'):
        print("This example requires a PDF file")
        return
    
    print("\nScanning for embedded images...")
    
    # Check for images
    doc = fitz.open(file_path)
    total_images = 0
    for page in doc:
        total_images += len(page.get_images(full=True))
    doc.close()
    
    if total_images == 0:
        print("✗ No images found in PDF")
        return
    
    print(f"✓ Found {total_images} image(s)")
    print("\nRunning OCR on images...")
    
    # Extract text from images
    image_text = extract_project_images(file_path)
    
    if image_text.strip():
        print(f"\n✓ Extracted {len(image_text)} characters from images")
        print("\nExtracted text:")
        print("-" * 60)
        print(image_text)
    else:
        print("\n✗ No text found in images")


def example_8_compare_methods():
    """Example 8: Compare different extraction methods"""
    print("\n" + "="*60)
    print("EXAMPLE 8: Compare Extraction Methods")
    print("="*60)
    
    file_path = input("Enter PDF file path: ").strip().strip('"').strip("'")
    
    if not os.path.exists(file_path):
        print(f"File not found: {file_path}")
        return
    
    if not file_path.lower().endswith('.pdf'):
        print("This example requires a PDF file")
        return
    
    print("\nComparing extraction methods...\n")
    
    # Method 1: Basic extraction
    from extractors.pdf_extractor import extract_pdf_text
    basic_text = extract_pdf_text(file_path)
    print(f"1. Basic extraction: {len(basic_text)} characters")
    
    # Method 2: Layout-aware extraction
    layout_text = detect_and_reconstruct_layout(file_path)
    print(f"2. Layout-aware extraction: {len(layout_text)} characters")
    
    # Method 3: Table-aware extraction
    from extractors.table_aware_extractor import extract_with_table_awareness
    table_aware_text = extract_with_table_awareness(file_path)
    print(f"3. Table-aware extraction: {len(table_aware_text)} characters")
    
    # Method 4: Full pipeline
    full_text = extract_resume_text(file_path)
    print(f"4. Full pipeline (recommended): {len(full_text)} characters")
    
    print("\n" + "-"*60)
    print("RECOMMENDATION")
    print("-"*60)
    print("Use the full pipeline (method 4) for best results.")
    print("It combines all methods with intelligent fallbacks.")


def main_menu():
    """Display menu and run examples"""
    while True:
        print("\n" + "="*60)
        print("RESUME EXTRACTION - EXAMPLE USAGE")
        print("="*60)
        print("\nBasic Examples:")
        print("1. Basic resume extraction")
        print("2. Extract and validate resume")
        print("3. Extract tables only (PDF)")
        print("4. Batch process multiple resumes")
        print("5. Extract and save to file")
        print("\nAdvanced Examples (Enhanced Features):")
        print("6. Multi-column layout detection")
        print("7. Extract text from embedded images")
        print("8. Compare extraction methods")
        print("\n0. Exit")
        
        choice = input("\nEnter choice (0-8): ").strip()
        
        if choice == '1':
            example_1_basic_extraction()
        elif choice == '2':
            example_2_validate_resume()
        elif choice == '3':
            example_3_extract_tables_only()
        elif choice == '4':
            example_4_batch_processing()
        elif choice == '5':
            example_5_save_to_file()
        elif choice == '6':
            example_6_multi_column_detection()
        elif choice == '7':
            example_7_extract_images()
        elif choice == '8':
            example_8_compare_methods()
        elif choice == '0':
            print("\nGoodbye!")
            break
        else:
            print("\n✗ Invalid choice. Please enter 0-8.")


if __name__ == "__main__":
    main_menu()
