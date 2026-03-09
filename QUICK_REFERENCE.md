# Quick Reference Card

## Installation
```bash
pip install -r requirements.txt
```

## Basic Usage
```bash
python main.py
```

## Test Components
```bash
python test_extraction.py resume.pdf
```

## Run Examples
```bash
python example_usage.py
```

## Key Modules

### Extract Resume
```python
from main import extract_resume_text
text = extract_resume_text('resume.pdf')
```

### Layout Reconstruction
```python
from extractors.layout_reconstructor import detect_and_reconstruct_layout
text = detect_and_reconstruct_layout('resume.pdf')
```

### Table Extraction
```python
from extractors.table_extractor import extract_tables_from_pdf
tables = extract_tables_from_pdf('resume.pdf')
```

### Image OCR
```python
from extractors.image_extractor_ocr import extract_images_from_pdf
image_text = extract_images_from_pdf('resume.pdf')
```

### Scanned PDF
```python
from extractors.scanned_pdf_extractor import extract_text_from_scanned_pdf
text = extract_text_from_scanned_pdf('scanned.pdf')
```

### Text Cleaning
```python
from utils.text_cleaner import clean_text
clean = clean_text(raw_text)
```

## Configuration

Edit `config.py`:

```python
# OCR confidence threshold
OCR_CONFIG['confidence_threshold'] = 0.5

# Layout detection sensitivity
LAYOUT_CONFIG['y_tolerance'] = 5

# Text cleaning options
CLEANING_CONFIG['remove_duplicates'] = True
```

## Supported Formats

| Format | Extension | Status |
|--------|-----------|--------|
| PDF | .pdf | ✓ |
| DOCX | .docx | ✓ |
| TXT | .txt | ✓ |
| PNG | .png | ✓ |
| JPG | .jpg, .jpeg | ✓ |
| BMP | .bmp | ✓ |
| TIFF | .tiff | ✓ |
| GIF | .gif | ✓ |

## Resume Types Supported

- ✓ Single column
- ✓ Two column
- ✓ Three column
- ✓ Table-heavy
- ✓ Scanned
- ✓ With embedded images
- ✓ Colored

## Pipeline Flow

```
File Input
    ↓
File Type Detection
    ↓
PDF Processing
    ├─ Layout Reconstruction
    ├─ Table Extraction
    └─ Image OCR
    ↓
Text Cleaning
    ↓
Final Output
```

## Common Commands

### Process single file:
```bash
python main.py
```

### Test extraction:
```bash
python test_extraction.py resume.pdf
```

### Batch process:
```python
from main import extract_resume_text
import os

for file in os.listdir('resumes/'):
    if file.endswith('.pdf'):
        text = extract_resume_text(f'resumes/{file}')
        print(f"Processed: {file}")
```

### Save to file:
```python
text = extract_resume_text('resume.pdf')
with open('output.txt', 'w', encoding='utf-8') as f:
    f.write(text)
```

## Troubleshooting

| Issue | Solution |
|-------|----------|
| Low OCR quality | Lower confidence threshold in config.py |
| Wrong column order | Adjust column_detection_threshold |
| Missing tables | Check if PDF has actual table structure |
| Import errors | Run `pip install -r requirements.txt` |

## File Structure

```
project/
├── main.py                    # Main entry point
├── config.py                  # Configuration
├── test_extraction.py         # Testing
├── example_usage.py           # Examples
├── extractors/
│   ├── layout_reconstructor.py
│   ├── table_extractor.py
│   ├── image_extractor_ocr.py
│   ├── pdf_extractor.py
│   └── ...
├── processors/
│   ├── pdf_processor.py
│   └── image_processor.py
└── utils/
    ├── text_cleaner.py
    ├── file_detector.py
    └── pdf_to_image.py
```

## Key Functions

| Function | Purpose |
|----------|---------|
| `extract_resume_text()` | Main extraction function |
| `detect_and_reconstruct_layout()` | Multi-column handling |
| `extract_tables_from_pdf()` | Table extraction |
| `extract_images_from_pdf()` | Image OCR |
| `clean_text()` | Text normalization |
| `is_resume()` | Resume validation |

## Performance Tips

1. Disable angle classification for speed:
   ```python
   OCR_CONFIG['use_angle_cls'] = False
   ```

2. Process large PDFs page by page

3. Use multiprocessing for batch operations

4. Cache OCR results for repeated processing

## Documentation

- `README.md` - Overview and features
- `USAGE_GUIDE.md` - Detailed usage instructions
- `IMPLEMENTATION_SUMMARY.md` - Technical details
- `QUICK_REFERENCE.md` - This file

## Support

1. Check documentation
2. Run test script
3. Review configuration
4. Check error messages
