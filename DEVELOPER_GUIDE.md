# Developer Guide - Enhanced Resume Parser

## Quick Start

### Installation
```bash
# Install dependencies
pip install -r requirements.txt

# Test extraction
python main.py
```

### Basic Usage
```python
from main import extract_resume_text

# Extract text from any resume format
text = extract_resume_text("path/to/resume.pdf")
print(text)
```

## Architecture

### Module Structure
```
extractors/
├── pdf_extractor.py           # Basic PDF text extraction
├── layout_reconstructor.py    # Multi-column layout detection (ENHANCED)
├── table_extractor.py         # Table extraction and formatting (ENHANCED)
├── table_aware_extractor.py   # Positional word extraction
├── image_ocr_extractor.py     # Image OCR extraction
├── project_image_ocr.py       # Project-specific image OCR
├── scanned_pdf_extractor.py   # Scanned PDF OCR
├── docx_extractor.py          # DOCX extraction
└── txt_extractor.py           # TXT extraction

processors/
├── pdf_processor.py           # Unified PDF pipeline (ENHANCED)
└── image_processor.py         # Image processing

utils/
├── file_detector.py           # File type detection
├── text_cleaner.py            # Text cleaning (ENHANCED)
├── text_organizer.py          # Section organization
├── format_fixer.py            # Output formatting
├── pdf_to_image.py            # PDF to image conversion
└── ...
```

## Key Components

### 1. Layout Reconstructor (Enhanced)

**Purpose:** Detect and handle multi-column layouts

**Key Functions:**
```python
def detect_and_reconstruct_layout(file_path):
    """Main entry point for layout-aware extraction"""
    
def detect_columns_adaptive(blocks, page_width):
    """Adaptive column detection using clustering"""
    
def distribute_blocks_to_columns_adaptive(blocks, page_width, num_columns, column_boundaries):
    """Distribute blocks to detected columns"""
```

**Usage:**
```python
from extractors.layout_reconstructor import detect_and_reconstruct_layout

text = detect_and_reconstruct_layout("two_column_resume.pdf")
```

**How It Works:**
1. Extracts text blocks with bounding boxes
2. Analyzes x-positions to find column boundaries
3. Identifies gaps >15% page width as column separators
4. Sorts blocks within columns (top-to-bottom, left-to-right)
5. Handles full-width headers separately

### 2. Table Extractor (Enhanced)

**Purpose:** Extract and format tables into readable text

**Key Functions:**
```python
def extract_tables_from_pdf(file_path):
    """Extract all tables from PDF"""
    
def format_table_to_text(table, seen_entries=None):
    """Format table into structured text"""
    
def has_tables(file_path):
    """Check if PDF contains tables"""
```

**Usage:**
```python
from extractors.table_extractor import extract_tables_from_pdf, has_tables

if has_tables("resume.pdf"):
    table_text = extract_tables_from_pdf("resume.pdf")
```

**Output Format:**
```
CompanyName
Role: Position Title
Duration: 2021–Present
Technologies: Python, Docker, AWS
```

### 3. Image OCR Extractor

**Purpose:** Extract text from embedded images

**Key Functions:**
```python
def extract_project_images(file_path):
    """Extract text from all images in PDF"""
    
def run_paddle_ocr(image):
    """Run OCR on PIL image"""
    
def clean_ocr_output(text):
    """Clean OCR noise and artifacts"""
```

**Usage:**
```python
from extractors.project_image_ocr import extract_project_images

image_text = extract_project_images("resume_with_images.pdf")
```

### 4. Text Cleaner (Enhanced)

**Purpose:** Clean and normalize extracted text

**Key Functions:**
```python
def clean_text(text):
    """Main cleaning function"""
    
def should_merge_lines(current_line, next_line):
    """Determine if lines should be merged"""
    
def fix_common_errors(text):
    """Fix OCR and extraction errors"""
```

**Usage:**
```python
from utils.text_cleaner import clean_text

cleaned = clean_text(raw_text)
```

**Fixes Applied:**
- Technology name corrections (Postgre → PostgreSQL)
- Email formatting (user @ email.com → user@email.com)
- Date ranges (2021 - 2023 → 2021–2023)
- Broken word merging
- Duplicate line removal

### 5. PDF Processor (Enhanced)

**Purpose:** Unified extraction pipeline with fallbacks

**Key Function:**
```python
def process_pdf(file_path):
    """
    Complete PDF extraction pipeline:
    1. Detect scanned vs. text-based
    2. Multi-column layout extraction
    3. Table extraction
    4. Image OCR
    5. Merge and organize
    6. Clean and format
    7. Fallback validation
    """
```

**Usage:**
```python
from processors.pdf_processor import process_pdf

final_text = process_pdf("complex_resume.pdf")
```

## Customization

### Adjusting OCR Confidence

**File:** `config.py`
```python
OCR_CONFIG = {
    'use_angle_cls': True,
    'lang': 'en',
    'confidence_threshold': 0.3,  # Lower = more text, more noise
}
```

### Adjusting Column Detection

**File:** `config.py`
```python
LAYOUT_CONFIG = {
    'y_tolerance': 5,  # Pixels for same-line detection
    'column_detection_threshold': 2,  # Min blocks per column
}
```

**In Code:** `extractors/layout_reconstructor.py`
```python
# Line 30: Adjust gap threshold for column detection
if gap > page_width * 0.15:  # Change 0.15 to adjust sensitivity
```

### Adjusting Scanned PDF Detection

**File:** `config.py`
```python
SCANNED_PDF_THRESHOLD = 50  # Characters - below this triggers OCR
```

### Adding Custom Text Fixes

**File:** `utils/text_cleaner.py`
```python
def fix_common_errors(text):
    fixes = {
        'wrong_text': 'correct_text',
        'Postgre': 'PostgreSQL',
        # Add your custom fixes here
    }
    
    for wrong, correct in fixes.items():
        text = text.replace(wrong, correct)
    
    return text
```

### Adding Custom Section Detection

**File:** `utils/text_organizer.py`
```python
SECTION_KEYWORDS = {
    'skills': ['skills', 'technical skills', 'technologies'],
    'custom_section': ['keyword1', 'keyword2'],  # Add custom section
}
```

## Testing

### Unit Testing

Create test for specific component:
```python
# test_layout.py
from extractors.layout_reconstructor import detect_and_reconstruct_layout

def test_two_column_layout():
    text = detect_and_reconstruct_layout("test_files/two_column.pdf")
    assert len(text) > 100
    assert "Contact" in text
    assert "Skills" in text
```

### Integration Testing

Use provided test script:
```bash
# Interactive mode
python test_enhanced_extraction.py

# Quick test
python test_enhanced_extraction.py path/to/resume.pdf
```

### Manual Testing

```python
from main import extract_resume_text

# Test extraction
text = extract_resume_text("test_resume.pdf")

# Validate output
print(f"Length: {len(text)}")
print(f"Lines: {len(text.split(chr(10)))}")
print(f"Preview:\n{text[:500]}")
```

## Debugging

### Enable Verbose Logging

The pipeline already includes progress messages. To add more:

```python
# In any extractor file
print(f"DEBUG: Processing block at ({x0}, {y0})")
print(f"DEBUG: Detected {num_columns} columns")
```

### Inspect Intermediate Results

```python
from extractors.layout_reconstructor import detect_and_reconstruct_layout
from extractors.table_extractor import extract_tables_from_pdf
from utils.text_cleaner import clean_text

# Step-by-step extraction
layout_text = detect_and_reconstruct_layout("resume.pdf")
print("LAYOUT TEXT:", layout_text[:500])

table_text = extract_tables_from_pdf("resume.pdf")
print("TABLE TEXT:", table_text[:500])

cleaned = clean_text(layout_text)
print("CLEANED TEXT:", cleaned[:500])
```

### Common Issues

**Issue:** Multi-column text is mixed up
- **Solution:** Adjust column detection threshold in `layout_reconstructor.py`
- **Line:** Change `gap > page_width * 0.15` to higher value (e.g., 0.20)

**Issue:** Tables not detected
- **Solution:** Check if `pdfplumber` can detect tables
```python
import pdfplumber
with pdfplumber.open("resume.pdf") as pdf:
    for page in pdf.pages:
        print(f"Tables on page: {len(page.extract_tables())}")
```

**Issue:** OCR produces too much noise
- **Solution:** Increase confidence threshold in `config.py`
```python
OCR_CONFIG = {
    'confidence_threshold': 0.5,  # Increase from 0.3
}
```

**Issue:** Text merging incorrectly
- **Solution:** Adjust merging logic in `text_cleaner.py`
```python
def should_merge_lines(current_line, next_line):
    # Add custom logic here
    if len(current_line) > 80:  # Don't merge long lines
        return False
```

## Performance Optimization

### Reduce OCR Processing

Skip small images:
```python
# In image_ocr_extractor.py
if image.width < 100 or image.height < 100:  # Increase threshold
    continue
```

### Cache OCR Results

```python
import pickle

def extract_with_cache(file_path):
    cache_file = f"{file_path}.cache"
    
    if os.path.exists(cache_file):
        with open(cache_file, 'rb') as f:
            return pickle.load(f)
    
    text = extract_resume_text(file_path)
    
    with open(cache_file, 'wb') as f:
        pickle.dump(text, f)
    
    return text
```

### Parallel Processing

For batch processing:
```python
from multiprocessing import Pool

def process_batch(file_paths):
    with Pool(4) as pool:  # 4 parallel processes
        results = pool.map(extract_resume_text, file_paths)
    return results
```

## Best Practices

### 1. Always Use the Unified Pipeline
```python
# Good
from main import extract_resume_text
text = extract_resume_text("resume.pdf")

# Avoid (unless you need specific component)
from extractors.pdf_extractor import extract_pdf_text
text = extract_pdf_text("resume.pdf")  # Misses enhancements
```

### 2. Handle Errors Gracefully
```python
try:
    text = extract_resume_text(file_path)
    if not text or len(text) < 50:
        print("Warning: Extraction produced minimal text")
except Exception as e:
    print(f"Extraction failed: {e}")
    text = None
```

### 3. Validate Output
```python
from main import is_resume

text = extract_resume_text("file.pdf")
if not is_resume(text):
    print("Warning: File may not be a resume")
```

### 4. Use Appropriate File Types
- PDF: Best support, all features available
- DOCX: Good support, no layout detection
- Images: OCR only, slower processing
- TXT: Basic support, no special handling

## Contributing

### Adding New Extractors

1. Create new file in `extractors/`
2. Implement extraction function
3. Add to `extractors/__init__.py`
4. Integrate into `processors/pdf_processor.py`

Example:
```python
# extractors/custom_extractor.py
def extract_custom_feature(file_path):
    """Extract custom feature from PDF"""
    # Implementation
    return extracted_text

# extractors/__init__.py
from .custom_extractor import extract_custom_feature
__all__ = [..., 'extract_custom_feature']

# processors/pdf_processor.py
from extractors.custom_extractor import extract_custom_feature

def process_pdf(file_path):
    # ... existing code ...
    custom_text = extract_custom_feature(file_path)
    # Merge with other results
```

### Code Style

- Use descriptive function names
- Add docstrings to all functions
- Include type hints where appropriate
- Add comments for complex logic
- Follow PEP 8 style guide

### Testing New Features

1. Create test file in `test_files/`
2. Add test case to `test_enhanced_extraction.py`
3. Run test suite
4. Validate output manually

## Support

### Documentation
- `README.md` - Project overview
- `ENHANCEMENTS.md` - Enhancement details
- `DEVELOPER_GUIDE.md` - This file
- `QUICKSTART.md` - Quick start guide
- `TROUBLESHOOTING.md` - Common issues

### Example Files
- `example_usage.py` - Usage examples
- `test_extraction.py` - Basic testing
- `test_enhanced_extraction.py` - Comprehensive testing

## Conclusion

This enhanced resume parser provides production-grade extraction with robust handling of complex layouts, tables, and images. The modular architecture allows easy customization and extension while maintaining reliability through comprehensive fallback mechanisms.
