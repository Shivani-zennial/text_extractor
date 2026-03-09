# Setup Guide

## Prerequisites

- Python 3.11 or higher
- pip (Python package manager)
- 2GB+ free disk space (for PaddleOCR models)
- Internet connection (for first-time model download)

## Installation Steps

### 1. Clone or Download Project

```bash
cd resume-parser
```

### 2. Create Virtual Environment (Recommended)

**Windows:**
```bash
python -m venv venv
venv\Scripts\activate
```

**Linux/Mac:**
```bash
python3 -m venv venv
source venv/bin/activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

This will install:
- pdfplumber (PDF text extraction)
- pymupdf (Layout analysis)
- python-docx (DOCX support)
- paddleocr (OCR engine)
- paddlepaddle (OCR backend)
- pillow (Image processing)
- pdf2image (PDF conversion)
- opencv-python (Image operations)
- numpy (Array operations)

### 4. First Run

```bash
python main.py
```

On first run, PaddleOCR will download required models (~200MB). This is a one-time download.

## Verification

### Test Installation

```bash
python -c "import pdfplumber, fitz, paddleocr; print('All imports successful!')"
```

### Run Test Suite

```bash
python test_extraction.py sample_resume.pdf
```

## Platform-Specific Notes

### Windows

1. **pdf2image** requires poppler:
   - Download: https://github.com/oschwartz10612/poppler-windows/releases
   - Extract and add to PATH
   - Or install via: `pip install pdf2image`

2. **Visual C++ Redistributable** may be required for some packages

### Linux (Ubuntu/Debian)

```bash
sudo apt-get update
sudo apt-get install -y poppler-utils
sudo apt-get install -y libgl1-mesa-glx  # For OpenCV
```

### macOS

```bash
brew install poppler
```

## Configuration

### 1. Edit config.py

```python
# Adjust OCR settings
OCR_CONFIG = {
    'confidence_threshold': 0.5,  # 0.0 to 1.0
    'lang': 'en',  # Language code
}

# Adjust layout detection
LAYOUT_CONFIG = {
    'y_tolerance': 5,  # Pixel tolerance
}
```

### 2. Test Configuration

```bash
python test_extraction.py your_resume.pdf
```

## Troubleshooting

### Issue: ModuleNotFoundError

**Solution:**
```bash
pip install -r requirements.txt --upgrade
```

### Issue: PaddleOCR model download fails

**Solution:**
- Check internet connection
- Try manual download from PaddleOCR GitHub
- Use VPN if in restricted region

### Issue: pdf2image error

**Solution:**
- Install poppler (see platform-specific notes)
- Verify poppler is in PATH

### Issue: OpenCV error

**Solution:**
```bash
pip uninstall opencv-python
pip install opencv-python-headless
```

### Issue: Memory error with large PDFs

**Solution:**
- Process pages individually
- Increase system memory
- Use smaller batch sizes

## Performance Optimization

### 1. Disable Angle Classification (Faster)

```python
# In config.py
OCR_CONFIG['use_angle_cls'] = False
```

### 2. Use GPU (If Available)

```bash
pip uninstall paddlepaddle
pip install paddlepaddle-gpu
```

### 3. Adjust Confidence Threshold

```python
# Lower = more results, less accurate
# Higher = fewer results, more accurate
OCR_CONFIG['confidence_threshold'] = 0.3
```

## Directory Structure

After setup, your directory should look like:

```
resume-parser/
├── venv/                      # Virtual environment
├── extractors/                # Extraction modules
├── processors/                # Processing modules
├── utils/                     # Utility functions
├── main.py                    # Main application
├── config.py                  # Configuration
├── requirements.txt           # Dependencies
├── README.md                  # Documentation
├── SETUP.md                   # This file
├── USAGE_GUIDE.md            # Usage instructions
└── test_extraction.py        # Testing script
```

## Quick Start After Setup

### 1. Process Single Resume

```bash
python main.py
# Enter: path/to/resume.pdf
```

### 2. Run Examples

```bash
python example_usage.py
```

### 3. Test Components

```bash
python test_extraction.py resume.pdf
```

## Updating

### Update Dependencies

```bash
pip install -r requirements.txt --upgrade
```

### Update PaddleOCR Models

```bash
pip install paddleocr --upgrade
```

## Uninstallation

### 1. Deactivate Virtual Environment

```bash
deactivate
```

### 2. Remove Project Directory

```bash
rm -rf resume-parser/  # Linux/Mac
rmdir /s resume-parser  # Windows
```

## Docker Setup (Optional)

### Dockerfile

```dockerfile
FROM python:3.11-slim

WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y \
    poppler-utils \
    libgl1-mesa-glx \
    && rm -rf /var/lib/apt/lists/*

# Copy requirements
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application
COPY . .

# Run
CMD ["python", "main.py"]
```

### Build and Run

```bash
docker build -t resume-parser .
docker run -it -v $(pwd)/resumes:/app/resumes resume-parser
```

## Environment Variables (Optional)

```bash
# Set OCR language
export PADDLE_OCR_LANG=en

# Set confidence threshold
export OCR_CONFIDENCE=0.5

# Set temp directory
export TEMP_DIR=/tmp/resume-parser
```

## Next Steps

1. Read `USAGE_GUIDE.md` for detailed usage
2. Review `QUICK_REFERENCE.md` for common commands
3. Check `example_usage.py` for code examples
4. Run `test_extraction.py` to verify setup

## Support

If you encounter issues:

1. Check this setup guide
2. Review error messages
3. Verify all dependencies installed
4. Check platform-specific requirements
5. Test with sample resume first

## Success Indicators

✓ All imports work without errors
✓ `python main.py` runs successfully
✓ PaddleOCR models downloaded
✓ Test extraction completes
✓ Sample resume processed correctly

## Common Setup Issues

| Issue | Cause | Solution |
|-------|-------|----------|
| Import errors | Missing dependencies | Run pip install |
| Poppler error | pdf2image dependency | Install poppler |
| OpenCV error | Display dependency | Use headless version |
| Memory error | Large files | Process in batches |
| Model download | Network issue | Check connection |

## Recommended Setup

For best results:

1. Use Python 3.11+
2. Create virtual environment
3. Install all dependencies
4. Test with sample resume
5. Configure settings in config.py
6. Review documentation

## Production Deployment

For production use:

1. Use virtual environment
2. Pin dependency versions
3. Set up logging
4. Configure error handling
5. Use process manager (systemd, supervisor)
6. Monitor resource usage
7. Set up backup/recovery

## Development Setup

For development:

```bash
# Install dev dependencies
pip install pytest black flake8 mypy

# Run tests
pytest

# Format code
black .

# Lint
flake8 .
```

## Ready to Use!

Once setup is complete, you're ready to extract text from resumes. Start with:

```bash
python main.py
```

Enjoy using the Resume Text Extraction System!
