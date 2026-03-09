# Resume Parser - Usage Guide

## Quick Start

### Basic Usage

```bash
python main.py
```

Enter the path to your resume file when prompted.

### Testing Components

```bash
python test_extraction.py path/to/resume.pdf
```

This will test all extraction components individually.

## Supported Resume Types

### 1. Single Column PDF Resume
Standard single-column layout with sections like Education, Experience, Skills.

**Example:**
```
John Doe
Software Engineer

Education
B.Tech Computer Science - MIT (2020)

Experience
Google - Software Engineer (2020-2023)
```

### 2. Two Column PDF Resume
Resume with sidebar (contact, skills) and main content area.

**Example:**
```
[Left Column]          [Right Column]
Contact                John Doe
Email: john@email.com  Software Engineer
Phone: 123-456-7890    
                       Experience
Skills                 Google - SWE
Python, Java           2020-2023
```

### 3. Three Column PDF Resume
Complex layout with multiple columns.

### 4. Table-Heavy Resume
Professional experience stored in tables.

**Example:**
```
| Company  | Role      | Duration   | Tech Stack        |
|----------|-----------|------------|-------------------|
| Google   | SWE       | 2020-2023  | Python, Go        |
| Facebook | Engineer  | 2018-2020  | React, Node.js    |
```

### 5. Scanned PDF Resume
Image-based PDF without selectable text.

### 6. Resume with Embedded Images
PDF containing images with text (project screenshots, certificates).

### 7. DOCX Resume
Microsoft Word format resume.

### 8. Image Resume
Resume as PNG, JPG, or other image format.

## Advanced Features

### Multi-Column Detection

The system automatically detects column layouts:

```python
from extractors.layout_reconstructor import detect_and_reconstruct_layout

text = detect_and_reconstruct_layout('resume.pdf')
```

Reading order: **Top → Left Column → Right Column**

### Table Extraction

Extract structured data from tables:

```python
from extractors.table_extractor import extract_tables_from_pdf

table_text = extract_tables_from_pdf('resume.pdf')
```

Output format:
```
Company: TechCorp
Role: Senior Engineer
Duration: 2021-Present
Technologies: Python, Docker
```

### Embedded Image OCR

Extract text from images within PDFs:

```python
from extractors.image_extractor_ocr import extract_images_from_pdf

image_text = extract_images_from_pdf('resume.pdf')
```

### Scanned Document Handling

Automatically detects and processes scanned PDFs:

```python
from extractors.scanned_pdf_extractor import extract_text_from_scanned_pdf

text = extract_text_from_scanned_pdf('scanned_resume.pdf')
```

## Configuration

Edit `config.py` to customize behavior:

### OCR Settings
```python
OCR_CONFIG = {
    'confidence_threshold': 0.5,  # Adjust OCR confidence
    'lang': 'en',  # Language
}
```

### Layout Detection
```python
LAYOUT_CONFIG = {
    'y_tolerance': 5,  # Line detection sensitivity
    'column_detection_threshold': 2,  # Column detection
}
```

### Text Cleaning
```python
CLEANING_CONFIG = {
    'remove_duplicates': True,
    'merge_split_sentences': True,
    'max_empty_lines': 2,
}
```

## Output Format

### Standard Output
```
Resume Parser Initialized!
============================================================

Processing: resume.pdf
------------------------------------------------------------
Detected file type: PDF
Extracting text with layout awareness...
Extracting tables...
Checking for embedded images...
Cleaning and normalizing text...

============================================================
VALIDATION
============================================================

✓ Resume detected successfully!

============================================================
EXTRACTED TEXT
============================================================

John Doe – Senior Software Engineer

Full-stack engineer with 6+ years experience.

Contact
Email: john@email.com
Phone: +91-9876543210

Skills
Python, JavaScript, React, Docker, AWS

==================================================
EXTRACTED TABLES
==================================================

Professional Experience

Company: TechCorp
Role: Senior Backend Engineer
Duration: 2021–Present
Technologies: Python, FastAPI, PostgreSQL

==================================================
TEXT FROM IMAGES
==================================================

Projects
Built microservices architecture
Designed REST APIs handling 2M+ requests/day

============================================================
Total characters extracted: 1234
============================================================
```

## Troubleshooting

### Issue: Low quality OCR results

**Solution:** Adjust confidence threshold in `config.py`:
```python
OCR_CONFIG = {
    'confidence_threshold': 0.3,  # Lower for more results
}
```

### Issue: Incorrect column detection

**Solution:** Adjust column detection threshold:
```python
LAYOUT_CONFIG = {
    'column_detection_threshold': 3,  # Higher for stricter detection
}
```

### Issue: Tables not detected

**Solution:** Check if PDF has actual table structure. Some visual tables are just text blocks.

### Issue: Missing text from images

**Solution:** Ensure PaddleOCR is properly installed:
```bash
pip install paddleocr paddlepaddle
```

## Performance Tips

1. **Large PDFs:** Process page by page if memory is limited
2. **Batch Processing:** Use multiprocessing for multiple resumes
3. **OCR Speed:** Disable angle classification if not needed:
   ```python
   OCR_CONFIG = {'use_angle_cls': False}
   ```

## API Usage

### Programmatic Usage

```python
from main import extract_resume_text, is_resume

# Extract text
text = extract_resume_text('resume.pdf')

# Validate
if is_resume(text):
    print("Valid resume!")
    print(text)
```

### Custom Pipeline

```python
from processors.pdf_processor import process_pdf
from utils.text_cleaner import clean_text

# Process PDF
raw_text = process_pdf('resume.pdf')

# Clean text
clean = clean_text(raw_text)

print(clean)
```

## Best Practices

1. **File Naming:** Use descriptive names: `john_doe_resume.pdf`
2. **File Quality:** Higher resolution for scanned documents (300 DPI+)
3. **Format:** PDF preferred over images for better accuracy
4. **Testing:** Test with sample resumes before production use
5. **Validation:** Always validate extracted text for completeness

## Error Handling

The system includes comprehensive error handling:

- Graceful fallbacks for failed extractions
- Automatic cleanup of temporary files
- Detailed error messages
- Multiple extraction method attempts

## Examples

### Example 1: Process Single Resume
```bash
python main.py
Enter resume file path: resumes/john_doe.pdf
```

### Example 2: Batch Processing
```python
import os
from main import extract_resume_text

resume_dir = 'resumes/'
for filename in os.listdir(resume_dir):
    if filename.endswith('.pdf'):
        path = os.path.join(resume_dir, filename)
        text = extract_resume_text(path)
        
        # Save to text file
        output_path = path.replace('.pdf', '.txt')
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(text)
```

### Example 3: Extract Specific Sections
```python
from main import extract_resume_text
import re

text = extract_resume_text('resume.pdf')

# Extract email
email = re.search(r'[\w\.-]+@[\w\.-]+\.\w+', text)
if email:
    print(f"Email: {email.group()}")

# Extract phone
phone = re.search(r'\+?\d[\d\s\-\(\)]{8,}\d', text)
if phone:
    print(f"Phone: {phone.group()}")
```

## Support

For issues or questions:
1. Check this guide
2. Review `README.md`
3. Test with `test_extraction.py`
4. Check configuration in `config.py`
