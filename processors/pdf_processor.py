from extractors.pdf_extractor import extract_pdf_text
from extractors.scanned_pdf_extractor import extract_text_from_scanned_pdf
from extractors.layout_reconstructor import detect_and_reconstruct_layout
from extractors.table_extractor import extract_tables_from_pdf, has_tables
from extractors.table_aware_extractor import extract_with_table_awareness
from extractors.project_image_ocr import extract_project_images
from utils.text_organizer import merge_sections, remove_duplicate_lines
from utils.format_fixer import clean_output
from utils.resume_cleaner import clean_resume_text
import fitz


def process_pdf(file_path):
    """
    Unified PDF extraction pipeline with enhanced multi-column, table, and image handling.
    
    Pipeline:
    1. Detect if scanned (low text content)
    2. Extract with layout reconstruction (multi-column handling)
    3. Extract tables separately with structured formatting
    4. Extract text from embedded images (OCR)
    5. Merge and organize all content
    6. Clean and format output
    7. Fallback to alternative methods if needed
    
    Handles:
    - Single column resumes
    - Two/three column layouts
    - Table-heavy resumes
    - Scanned PDFs
    - Image-based resumes
    - Mixed layouts
    """
    
    print("Starting PDF extraction pipeline...")
    
    # Step 1: Try basic text extraction to check if scanned
    print("Checking PDF type...")
    basic_text = extract_pdf_text(file_path)
    
    # Step 2: Check if scanned PDF (very little text extracted)
    if len(basic_text.strip()) < 50:
        print("Scanned PDF detected. Running full-page OCR...")
        text = extract_text_from_scanned_pdf(file_path)
        cleaned = remove_duplicate_lines(text)
        return clean_output(cleaned)
    
    # Step 3: Multi-column layout reconstruction
    print("Extracting text with multi-column layout awareness...")
    layout_text = detect_and_reconstruct_layout(file_path)
    
    # Step 4: Extract tables with structured formatting
    table_text = ""
    print("Checking for tables...")
    if has_tables(file_path):
        print("Tables detected! Extracting with structured formatting...")
        table_text = extract_tables_from_pdf(file_path)
        if table_text.strip():
            print(f"  ✓ Extracted {len(table_text)} characters from tables")
        else:
            print("  No table content extracted, trying alternative method...")
            # Fallback to table-aware extraction
            table_aware_text = extract_with_table_awareness(file_path)
            if len(table_aware_text.strip()) > len(layout_text.strip()):
                print("  ✓ Alternative method produced better results")
                layout_text = table_aware_text
    else:
        print("  No tables found in PDF")
    
    # Step 5: Extract text from embedded images (Projects/Highlights)
    print("Checking for embedded images...")
    image_text = ""
    try:
        image_text = extract_project_images(file_path)
        if image_text.strip():
            print(f"  ✓ Extracted {len(image_text)} characters from images")
    except Exception as e:
        print(f"  Image extraction error: {e}")
    
    # Step 6: Merge all content with proper section ordering
    print("Organizing sections and merging content...")
    final_text = merge_sections(layout_text, table_text, image_text)
    
    # Step 7: Remove duplicates
    print("Removing duplicate lines...")
    final_text = remove_duplicate_lines(final_text)
    
    # Step 8: Clean and format output
    print("Applying final formatting...")
    final_text = clean_output(final_text)
    
    # Step 9: Fallback validation
    if not final_text.strip() or len(final_text.strip()) < 100:
        print("Warning: Extracted text is too short, trying fallback methods...")
        
        # Try table-aware extraction as fallback
        fallback_text = extract_with_table_awareness(file_path)
        if len(fallback_text.strip()) > len(final_text.strip()):
            print("  ✓ Fallback method produced better results")
            final_text = clean_output(fallback_text)
        else:
            # Last resort: use basic extraction
            print("  Using basic extraction as last resort")
            final_text = clean_output(basic_text)
    
    # Step 10: Apply comprehensive resume-specific cleaning
    print("Applying resume-specific cleaning and organization...")
    final_text = clean_resume_text(final_text)
    
    print("✓ PDF extraction complete!")
    return final_text