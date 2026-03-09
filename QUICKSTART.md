# Quick Start Guide

## Installation (2 minutes)

```bash
# 1. Navigate to project directory
cd seconde_way_Copy

# 2. Activate virtual environment
venv\Scripts\activate  # Windows
source venv/bin/activate  # Linux/Mac

# 3. Install dependencies (if not already installed)
pip install -r requirements.txt
```

## First Run (30 seconds)

```bash
python main.py
```

When prompted, enter the path to your resume file:
```
Enter resume file path: C:\Users\user\Documents\resume.pdf
```

**Note:** On first run, PaddleOCR will download models (~200MB). This is one-time only.

## Expected Output

```
Resume Parser Initialized!
============================================================

Processing: C:\Users\user\Documents\resume.pdf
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

Contact
Email: john@email.com
Phone: +91-9876543210

Skills
Python, JavaScript, React, Docker, AWS

...

============================================================
Total characters extracted: 1234
============================================================
```

## Common Issues

### Issue 1: PaddleOCR Warnings
**You may see:**
```
Checking connectivity to the model hosters...
```

**This is normal!** First run downloads models. Wait 1-2 minutes.

### Issue 2: File Path Error
**Wrong:**
```
Enter resume file path: C:\Users\user\resume.pdf
```

**Right (use one of these):**
```
C:/Users/user/resume.pdf
C:\\Users\\user\\resume.pdf
r"C:\Users\user\resume.pdf"
```

### Issue 3: Module Not Found
```bash
pip install -r requirements.txt --upgrade
```

## Test Files

Create a simple test:

1. Save any PDF resume as `test_resume.pdf`
2. Run:
```bash
python main.py
```
3. Enter: `test_resume.pdf`

## What It Does

1. ✓ Detects file type (PDF, DOCX, TXT, Image)
2. ✓ Extracts text with layout awareness
3. ✓ Handles multi-column layouts
4. ✓ Extracts tables
5. ✓ Runs OCR on images/scanned PDFs
6. ✓ Cleans and formats text
7. ✓ Validates if it's a resume

## Supported Formats

| Format | Extension | Example |
|--------|-----------|---------|
| PDF | .pdf | resume.pdf |
| Word | .docx | resume.docx |
| Text | .txt | resume.txt |
| Image | .png, .jpg | resume.png |

## Next Steps

### Try Examples
```bash
python example_usage.py
```

### Test Components
```bash
python test_extraction.py your_resume.pdf
```

### Batch Process
```python
from main import extract_resume_text
import os

for file in os.listdir('resumes/'):
    if file.endswith('.pdf'):
        text = extract_resume_text(f'resumes/{file}')
        print(f"Processed: {file}")
```

## Tips

1. **Use absolute paths:** `C:/Users/user/resume.pdf`
2. **Close file before processing:** Don't have PDF open
3. **Wait for first run:** Model download takes time
4. **Check file size:** Large files (>10MB) take longer
5. **Test with simple file first:** Single page PDF

## Performance

| Resume Type | Processing Time |
|-------------|----------------|
| Simple PDF (1 page) | 1-2 seconds |
| Two-column PDF | 2-3 seconds |
| Scanned PDF | 5-10 seconds |
| Image resume | 5-10 seconds |

## Getting Help

1. Check `TROUBLESHOOTING.md` for common issues
2. Review `USAGE_GUIDE.md` for detailed instructions
3. See `QUICK_REFERENCE.md` for commands

## Success Checklist

- [ ] Virtual environment activated
- [ ] Dependencies installed
- [ ] `python main.py` runs without errors
- [ ] Can enter file path
- [ ] Text is extracted
- [ ] Output looks correct

## Ready to Go!

You're all set! Start extracting resume text:

```bash
python main.py
```

Happy extracting! 🚀
