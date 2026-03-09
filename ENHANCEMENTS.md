# Resume Parser Enhancements

## Overview

This document describes the production-grade enhancements made to the resume extraction pipeline to handle complex layouts, tables, and embedded images.

## Key Enhancements

### 1. Multi-Column Layout Detection (Enhanced)

**File:** `extractors/layout_reconstructor.py`

**Improvements:**
- Adaptive column detection using clustering algorithm
- Handles 1, 2, and 3 column layouts
- Detects headers spanning multiple columns
- Preserves reading order: top → left → right
- Filters noise and small blocks

**Algorithm:**
```
1. Extract x-centers of text blocks
2. Identify significant gaps (>15% page width)
3. Cluster blocks into columns based on gaps
4. Sort within columns: top-to-bottom, left-to-right
5. Handle full-width headers separately
```

**Example Output:**
```
[Header spanning full width]

[Left Column Content]    [Right Column Content]
Contact                  Skills
Email: user@email.com    Python, JavaScript
Phone: +91-1234567890    React, Node.js, Docker
```

### 2. Enhanced Table Extraction

**File:** `extractors/table_extractor.py`

**Improvements:**
- Intelligent header detection
- Structured formatting with labels
- Content-based label inference
- Duplicate detection and removal
- Handles multi-column tables

**Output Format:**
```
TechCorp
Role: Senior Backend Engineer
Duration: 2021–Present
Technologies: Python, FastAPI, PostgreSQL, Docker

StartupXYZ
Role: Software Engineer
Duration: 2019–2021
Technologies: Node.js, React, MongoDB
```

**Features:**
- Detects header rows automatically
- Maps headers to standardized labels (Role, Duration, Technologies)
- Infers labels from content when headers are missing
- Removes duplicate entries

### 3. Embedded Image OCR

**Files:** 
- `extractors/project_image_ocr.py`
- `extractors/image_ocr_extractor.py`

**Capabilities:**
- Extracts images from PDF pages
- Filters out small images (icons/logos)
- Runs PaddleOCR on meaningful images
- Cleans OCR output (removes noise)
- Appends to Projects section

**Pipeline:**
```
1. Detect images in PDF (PyMuPDF)
2. Filter by size (>50x50 pixels)
3. Convert to PIL Image
4. Run PaddleOCR
5. Clean output (remove noise, fix spacing)
6. Append to final text
```

### 4. Enhanced Text Cleaning

**File:** `utils/text_cleaner.py`

**Improvements:**
- Resume-specific line merging heuristics
- Common OCR error fixes
- Technology name corrections
- Email and phone number formatting
- Date range normalization

**Fixes Applied:**
- `Postgre` → `PostgreSQL`
- `Mongo DB` → `MongoDB`
- `Node JS` → `Node.js`
- `Java Script` → `JavaScript`
- `2021 - 2023` → `2021–2023`
- Email spacing: `user @ email.com` → `user@email.com`

### 5. Unified Extraction Pipeline

**File:** `processors/pdf_processor.py`

**Enhanced Flow:**
```
1. Detect PDF type (scanned vs. text-based)
   ↓
2. If scanned: Full-page OCR
   ↓
3. Multi-column layout reconstruction
   ↓
4. Table extraction with structured formatting
   ↓
5. Embedded image OCR
   ↓
6. Merge and organize sections
   ↓
7. Remove duplicates
   ↓
8. Clean and format output
   ↓
9. Fallback validation and alternative methods
```

**Fallback Logic:**
- If layout extraction fails → Try table-aware extraction
- If table extraction fails → Use positional word extraction
- If all methods produce minimal text → Use basic extraction
- Validates output length and quality

## Supported Resume Types

### ✅ Single Column Resumes
- Traditional top-to-bottom layout
- Simple text extraction with cleaning

### ✅ Two Column Resumes
- Left column: Contact, Skills, Education
- Right column: Experience, Projects
- Proper reading order maintained

### ✅ Three Column Resumes
- Multiple narrow columns
- Adaptive boundary detection
- Sequential column processing

### ✅ Table-Heavy Resumes
- Experience in table format
- Structured extraction with labels
- Fallback to positional extraction

### ✅ Scanned PDFs
- Full-page OCR using PaddleOCR
- Text cleaning and normalization
- Handles low-quality scans

### ✅ Image-Based Resumes
- PNG, JPG, JPEG, BMP, TIFF, GIF
- Direct OCR processing
- Same cleaning pipeline

### ✅ Mixed Layouts
- Header spanning columns
- Combination of text and tables
- Embedded images with text

## Output Quality

### Clean, Readable Format
```
Rahul Sharma – Senior Software Engineer
Full-stack engineer with 6+ years experience in backend systems.

Contact
Email: rahul.sharma@email.com
Phone: +91-9876543210
Location: Bangalore, India

Skills
Python, JavaScript, React, Node.js, FastAPI, Docker, AWS

Professional Experience

TechCorp
Role: Senior Backend Engineer
Duration: 2021–Present
Technologies: Python, FastAPI, PostgreSQL, Docker

StartupXYZ
Role: Software Engineer
Duration: 2019–2021
Technologies: Node.js, React, MongoDB

Projects
Built microservices architecture using Python, Docker, Kubernetes
Designed REST APIs handling 2M+ requests/day
Led migration to AWS infrastructure
```

## Testing

### Test Script
Run `test_enhanced_extraction.py` to validate enhancements:

```bash
# Interactive mode
python test_enhanced_extraction.py

# Quick test
python test_enhanced_extraction.py path/to/resume.pdf

# Full test suite
python test_enhanced_extraction.py
# Choose option 1
```

### Test Scenarios
1. Single column resume
2. Two column resume
3. Three column resume
4. Table-heavy resume
5. Resume with embedded images
6. Scanned PDF
7. Mixed layout

## Error Handling

### Robust Fallbacks
- Multiple extraction methods tried in sequence
- Graceful degradation if advanced features fail
- Always returns best available result

### Logging
- Detailed progress messages
- Error reporting with context
- Success/failure indicators

## Performance

### Optimizations
- Single OCR initialization (reused across pages)
- Efficient block filtering (removes noise early)
- Smart fallback (only when needed)
- Duplicate removal (prevents redundant processing)

### Typical Processing Time
- Simple PDF: 1-3 seconds
- Multi-column PDF: 2-5 seconds
- Table-heavy PDF: 3-7 seconds
- Scanned PDF: 5-15 seconds (depends on pages)
- With images: +2-5 seconds per image

## Dependencies

All required packages in `requirements.txt`:
- `pdfplumber` - Table and text extraction
- `pymupdf` (fitz) - Layout analysis and image extraction
- `python-docx` - DOCX support
- `paddleocr` - OCR engine
- `paddlepaddle` - OCR backend
- `pillow` - Image processing
- `pdf2image` - PDF to image conversion
- `opencv-python` - Image preprocessing
- `numpy` - Array operations

## Configuration

Settings in `config.py`:
- OCR confidence threshold: 0.3
- Y-tolerance for line detection: 5 pixels
- Column detection threshold: 2 blocks minimum
- Scanned PDF threshold: 50 characters

## Usage

### Basic Usage
```python
from main import extract_resume_text

# Extract from any supported format
text = extract_resume_text("resume.pdf")
print(text)
```

### Advanced Usage
```python
from processors.pdf_processor import process_pdf
from extractors.layout_reconstructor import detect_and_reconstruct_layout
from extractors.table_extractor import extract_tables_from_pdf

# Multi-column extraction only
layout_text = detect_and_reconstruct_layout("resume.pdf")

# Table extraction only
table_text = extract_tables_from_pdf("resume.pdf")

# Full pipeline
final_text = process_pdf("resume.pdf")
```

## Limitations

### Known Limitations
1. Very complex nested tables may not format perfectly
2. Handwritten text in images has lower OCR accuracy
3. Extremely low-quality scans may produce errors
4. Non-English text requires OCR language configuration

### Workarounds
1. Use table-aware extraction as fallback
2. Increase OCR confidence threshold for cleaner output
3. Pre-process images to improve quality
4. Configure PaddleOCR language in extractors

## Future Enhancements

### Potential Improvements
- [ ] Support for more languages (multi-language OCR)
- [ ] Better handling of nested tables
- [ ] Chart and graph text extraction
- [ ] Resume section classification using ML
- [ ] Structured JSON output format
- [ ] Batch processing support
- [ ] API endpoint for web integration

## Conclusion

The enhanced extraction pipeline provides production-grade resume parsing with:
- ✅ Robust multi-column handling
- ✅ Structured table extraction
- ✅ Embedded image OCR
- ✅ Comprehensive error handling
- ✅ Clean, readable output
- ✅ Multiple fallback mechanisms

The system handles diverse resume formats while maintaining high extraction quality and reliability.
