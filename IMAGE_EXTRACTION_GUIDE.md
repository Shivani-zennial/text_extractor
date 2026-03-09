# Image Extraction Guide

## Overview

The image extractor now provides detailed feedback and better text extraction from embedded images in PDFs.

## What Was Improved

### 1. Lower Confidence Threshold
- **Before:** 0.5 (50% confidence required)
- **After:** 0.3 (30% confidence required)
- **Result:** More text detected from images

### 2. Detailed Logging
The extractor now shows:
- Number of images found per page
- Image dimensions
- Processing status for each image
- Characters extracted per image
- Total images processed

### 3. Small Image Filtering
- Automatically skips images smaller than 50x50 pixels
- Prevents processing of icons, logos, and decorative elements
- Focuses on content-rich images

### 4. Better Output Formatting
Images are now labeled with:
- Image number
- Page number
- Clear section headers

## Expected Output

### Console Output
```
Checking for embedded images...
  Found 2 image(s) on page 1
    Skipping small image 1 (32x32)
    Processing image 2 (800x600)...
    ✓ Extracted 245 characters from image
  Total: Extracted text from 1 image(s)
```

### Text Output
```
============================================================
PROFESSIONAL EXPERIENCE (FROM TABLES)
============================================================

Company: StartupXYZ
Role: Software Engineer
Duration: 2019–2021
Key Technologies: Node.js, React, MongoDB

Company: FinTech Labs
Role: Junior Developer
Duration: 2017–2019
Key Technologies: Java, Spring Boot, MySQL

============================================================
PROJECTS (FROM EMBEDDED IMAGES)
============================================================

--- Image 1 (Page 1) ---
Built microservices architecture using Python, Docker, Kubernetes
Designed REST APIs handling 2M+ requests/day
Led migration to AWS infrastructure
Implemented CI/CD pipelines using GitHub Actions
```

## How It Works

### 1. Image Detection
```python
# Scans each page for embedded images
image_list = page.get_images(full=True)
```

### 2. Size Filtering
```python
# Skip small images (icons, logos)
if image.width < 50 or image.height < 50:
    continue
```

### 3. OCR Processing
```python
# Run PaddleOCR on image
result = ocr.ocr(img_array, cls=True)
```

### 4. Confidence Filtering
```python
# Only include text with >30% confidence
if confidence > 0.3:
    extracted_text += text
```

## Troubleshooting

### Issue: No images detected

**Possible causes:**
1. PDF has no embedded images
2. Images are too small (<50x50)
3. Images are background/decorative

**Check:**
```python
# Run test to see what's detected
python test_extraction.py your_resume.pdf
```

### Issue: No text extracted from images

**Possible causes:**
1. Images contain graphics, not text
2. Text is too small or blurry
3. Image quality is poor

**Solutions:**
1. Lower confidence threshold in `config.py`:
```python
OCR_CONFIG = {
    'confidence_threshold': 0.2,  # Even lower
}
```

2. Check image quality in PDF manually

### Issue: Wrong text extracted

**Possible causes:**
1. Image has complex layout
2. Text is rotated or skewed
3. Low image resolution

**Solutions:**
1. Enable angle classification (already enabled)
2. Improve source PDF quality
3. Use higher resolution images

## Configuration

### Adjust Confidence Threshold

Edit `config.py`:
```python
OCR_CONFIG = {
    'confidence_threshold': 0.3,  # 0.0 to 1.0
}
```

**Guidelines:**
- 0.5+ : High confidence, fewer results
- 0.3-0.5 : Balanced (recommended)
- 0.0-0.3 : Low confidence, more results (may include errors)

### Adjust Minimum Image Size

Edit `extractors/image_extractor_ocr.py`:
```python
# Skip very small images
if image.width < 50 or image.height < 50:  # Change these values
    continue
```

**Guidelines:**
- 50x50 : Skip icons/logos (recommended)
- 100x100 : Skip small graphics
- 200x200 : Only process large images

## Testing

### Test Image Extraction

```bash
python test_extraction.py resume.pdf
```

Look for:
```
Testing Image Extraction
============================================================
  Found X image(s) on page Y
  ✓ Extracted Z characters from image
```

### Manual Test

```python
from extractors.image_extractor_ocr import extract_images_from_pdf

text = extract_images_from_pdf('resume.pdf')
print(text)
```

## Performance

### Processing Time

| Image Size | Processing Time |
|------------|----------------|
| 100x100 | <1 second |
| 500x500 | 1-2 seconds |
| 1000x1000 | 2-4 seconds |
| 2000x2000 | 4-8 seconds |

### Optimization Tips

1. **Disable angle classification** (faster, less accurate):
```python
ocr = PaddleOCR(use_angle_cls=False, lang='en')
```

2. **Resize large images** before OCR:
```python
# In image_extractor_ocr.py
if image.width > 2000:
    image = image.resize((2000, int(image.height * 2000 / image.width)))
```

3. **Skip images** if not needed:
```python
# In pdf_processor.py
# Comment out image extraction
# image_text = extract_images_from_pdf(file_path)
```

## Common Image Types in Resumes

### 1. Project Screenshots
- Usually large (500x500+)
- Contains code, UI, or architecture diagrams
- May have text overlays

### 2. Certificates/Awards
- Medium size (300x400)
- Contains text (names, dates, titles)
- Usually high quality

### 3. Logos/Icons
- Small (<100x100)
- Decorative, no useful text
- Automatically skipped

### 4. Charts/Graphs
- Variable size
- May contain labels and numbers
- OCR may extract data points

## Best Practices

### For Resume Creators

1. **Use high-resolution images** (300 DPI+)
2. **Ensure text is clear** and readable
3. **Avoid rotated text** when possible
4. **Use standard fonts** in images
5. **Keep images large enough** (>200x200)

### For Extraction

1. **Test with sample first**
2. **Check console output** for debugging
3. **Adjust confidence** if needed
4. **Verify extracted text** manually
5. **Report issues** with specific PDFs

## Example Output Formats

### Format 1: Project Highlights
```
--- Image 1 (Page 1) ---
E-Commerce Platform
Built scalable microservices
Handled 1M+ daily users
Tech: Python, Docker, AWS
```

### Format 2: Certifications
```
--- Image 1 (Page 2) ---
AWS Certified Solutions Architect
Amazon Web Services
Issued: January 2023
Credential ID: ABC123XYZ
```

### Format 3: Technical Skills
```
--- Image 1 (Page 1) ---
Programming: Python, Java, JavaScript
Frameworks: React, Django, Spring Boot
Tools: Docker, Kubernetes, Jenkins
Cloud: AWS, Azure, GCP
```

## Debugging

### Enable Verbose Logging

The extractor already provides detailed logging. To see more:

```python
# In image_extractor_ocr.py
print(f"Debug: Image format: {base_image['ext']}")
print(f"Debug: Image size: {len(image_bytes)} bytes")
print(f"Debug: OCR result: {result}")
```

### Save Extracted Images

To debug what images are being processed:

```python
# In image_extractor_ocr.py
# After: image = Image.open(io.BytesIO(image_bytes))
image.save(f"debug_image_{page_num}_{img_index}.png")
```

## Summary

The improved image extractor now:
- ✓ Provides detailed feedback
- ✓ Filters out small/decorative images
- ✓ Uses lower confidence threshold (30%)
- ✓ Labels extracted text by image and page
- ✓ Shows processing status
- ✓ Handles errors gracefully

**Result:** Better text extraction from embedded images with clear, organized output.
