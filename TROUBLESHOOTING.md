# Troubleshooting Guide

## Common Issues and Solutions

### 1. PaddleOCR Parameter Error

**Error:**
```
ValueError: Unknown argument: show_log
```

**Solution:**
This has been fixed. The `show_log` parameter has been removed from all PaddleOCR initializations.

**If you still see this:**
```bash
pip install paddleocr --upgrade
```

---

### 2. Model Download Warnings

**Warning:**
```
Checking connectivity to the model hosters, this may take a while.
```

**Solution:**
This is normal on first run. PaddleOCR downloads models (~200MB). To bypass:
```bash
# Set environment variable before running
set PADDLE_PDX_DISABLE_MODEL_SOURCE_CHECK=True  # Windows
export PADDLE_PDX_DISABLE_MODEL_SOURCE_CHECK=True  # Linux/Mac
```

Or the code now sets this automatically.

---

### 3. urllib3 Warning

**Warning:**
```
RequestsDependencyWarning: urllib3 (2.6.3) or chardet doesn't match a supported version
```

**Solution:**
```bash
pip install urllib3==1.26.18 --force-reinstall
pip install requests --upgrade
```

---

### 4. Import Errors

**Error:**
```
ModuleNotFoundError: No module named 'paddleocr'
```

**Solution:**
```bash
pip install -r requirements.txt
```

Or install individually:
```bash
pip install paddleocr paddlepaddle pdfplumber pymupdf python-docx pillow pdf2image opencv-python numpy
```

---

### 5. pdf2image Error

**Error:**
```
PDFInfoNotInstalledError: Unable to get page count. Is poppler installed and in PATH?
```

**Solution:**

**Windows:**
1. Download poppler: https://github.com/oschwartz10612/poppler-windows/releases
2. Extract to `C:\Program Files\poppler`
3. Add `C:\Program Files\poppler\Library\bin` to PATH

**Linux:**
```bash
sudo apt-get install poppler-utils
```

**macOS:**
```bash
brew install poppler
```

---

### 6. OpenCV Error

**Error:**
```
ImportError: libGL.so.1: cannot open shared object file
```

**Solution:**

**Option 1 - Install system dependencies:**
```bash
sudo apt-get install libgl1-mesa-glx  # Linux
```

**Option 2 - Use headless version:**
```bash
pip uninstall opencv-python
pip install opencv-python-headless
```

---

### 7. Memory Error

**Error:**
```
MemoryError: Unable to allocate array
```

**Solution:**
- Process smaller PDFs
- Process pages individually
- Increase system RAM
- Close other applications

**Code fix:**
```python
# Process pages one at a time instead of all at once
```

---

### 8. PaddleOCR Model Download Fails

**Error:**
```
ConnectionError: Failed to download model
```

**Solution:**
1. Check internet connection
2. Try with VPN if in restricted region
3. Manual download:
   - Visit: https://github.com/PaddlePaddle/PaddleOCR
   - Download models manually
   - Place in `~/.paddleocr/`

---

### 9. Slow Performance

**Issue:**
OCR is very slow

**Solution:**

**Option 1 - Disable angle classification:**
```python
# In extractors/image_extractor_ocr.py
ocr = PaddleOCR(use_angle_cls=False, lang='en')
```

**Option 2 - Use GPU:**
```bash
pip uninstall paddlepaddle
pip install paddlepaddle-gpu
```

**Option 3 - Lower image resolution:**
```python
# In utils/pdf_to_image.py
images = convert_from_path(pdf_path, dpi=150)  # Lower DPI
```

---

### 10. Incorrect Text Extraction

**Issue:**
Text is jumbled or in wrong order

**Solution:**
1. Check if PDF is scanned (should trigger OCR)
2. Adjust layout detection tolerance in `config.py`:
```python
LAYOUT_CONFIG = {
    'y_tolerance': 3,  # Lower for stricter line detection
}
```

---

### 11. Tables Not Detected

**Issue:**
Tables are not being extracted

**Solution:**
1. Check if PDF has actual table structure (not just visual lines)
2. Try with different PDF
3. Some tables are just text blocks - will be extracted as regular text

---

### 12. Missing Text from Images

**Issue:**
Embedded images not being processed

**Solution:**
1. Ensure PaddleOCR is installed correctly
2. Check image quality in PDF
3. Lower confidence threshold in `config.py`:
```python
OCR_CONFIG = {
    'confidence_threshold': 0.3,  # Lower for more results
}
```

---

### 13. File Not Found Error

**Error:**
```
FileNotFoundError: [Errno 2] No such file or directory
```

**Solution:**
1. Use absolute path: `C:\Users\user\resume.pdf`
2. Use forward slashes: `C:/Users/user/resume.pdf`
3. Use raw string: `r"C:\Users\user\resume.pdf"`
4. Remove quotes when entering path

---

### 14. Permission Error

**Error:**
```
PermissionError: [Errno 13] Permission denied
```

**Solution:**
1. Close the file if it's open
2. Run with administrator privileges
3. Check file permissions
4. Move file to user directory

---

### 15. Encoding Error

**Error:**
```
UnicodeDecodeError: 'charmap' codec can't decode byte
```

**Solution:**
Already handled in code with `encoding='utf-8'`. If still occurs:
```python
with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
    text = f.read()
```

---

## Quick Fixes

### Reset Everything
```bash
# Deactivate virtual environment
deactivate

# Remove virtual environment
rmdir /s venv  # Windows
rm -rf venv    # Linux/Mac

# Recreate
python -m venv venv
venv\Scripts\activate  # Windows
source venv/bin/activate  # Linux/Mac

# Reinstall
pip install -r requirements.txt
```

### Clear PaddleOCR Cache
```bash
# Windows
rmdir /s %USERPROFILE%\.paddleocr

# Linux/Mac
rm -rf ~/.paddleocr
```

### Test Installation
```bash
python -c "import pdfplumber, fitz, paddleocr; print('OK')"
```

---

## Environment Variables

Set these to suppress warnings/logs:

**Windows:**
```cmd
set FLAGS_allocator_strategy=auto_growth
set GLOG_minloglevel=2
set PADDLE_PDX_DISABLE_MODEL_SOURCE_CHECK=True
```

**Linux/Mac:**
```bash
export FLAGS_allocator_strategy=auto_growth
export GLOG_minloglevel=2
export PADDLE_PDX_DISABLE_MODEL_SOURCE_CHECK=True
```

**Python (already in code):**
```python
import os
os.environ['FLAGS_allocator_strategy'] = 'auto_growth'
os.environ['GLOG_minloglevel'] = '2'
os.environ['PADDLE_PDX_DISABLE_MODEL_SOURCE_CHECK'] = 'True'
```

---

## Debugging Steps

1. **Test imports:**
```bash
python -c "import paddleocr; print('PaddleOCR OK')"
python -c "import pdfplumber; print('pdfplumber OK')"
python -c "import fitz; print('PyMuPDF OK')"
```

2. **Test with simple file:**
```bash
python main.py
# Enter path to simple single-page PDF
```

3. **Check versions:**
```bash
pip list | grep paddle
pip list | grep pdf
```

4. **Run test script:**
```bash
python test_extraction.py sample.pdf
```

---

## Getting Help

If issues persist:

1. Check error message carefully
2. Search error in this guide
3. Verify all dependencies installed
4. Test with sample resume
5. Check Python version (3.11+ required)
6. Try in fresh virtual environment

---

## Known Limitations

1. **Very large PDFs (>100 pages):** May be slow or run out of memory
2. **Heavily encrypted PDFs:** May not extract
3. **Complex layouts (4+ columns):** May not detect correctly
4. **Low quality scans (<150 DPI):** OCR accuracy reduced
5. **Handwritten text:** Not supported by OCR
6. **Non-English text:** Change `lang` parameter in OCR config

---

## Performance Benchmarks

Typical processing times:

| Resume Type | Pages | Time |
|-------------|-------|------|
| Simple PDF | 1 | 1-2s |
| Two-column PDF | 1 | 2-3s |
| Table-heavy PDF | 2 | 3-5s |
| Scanned PDF | 1 | 5-10s |
| Image resume | 1 | 5-10s |

*Times on average hardware with CPU processing*

---

## Contact & Support

For persistent issues:
1. Review all documentation
2. Check GitHub issues (if applicable)
3. Verify system requirements
4. Test with provided examples
