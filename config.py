"""
Configuration settings for resume extraction pipeline.
"""

# OCR Settings
OCR_CONFIG = {
    'use_angle_cls': True,
    'lang': 'en',
    'confidence_threshold': 0.3,  # Minimum confidence for OCR results (lowered for better detection)
}

# Layout Detection Settings
LAYOUT_CONFIG = {
    'y_tolerance': 5,  # Pixels tolerance for same line detection
    'column_detection_threshold': 2,  # Minimum blocks per column
}

# Scanned PDF Detection
SCANNED_PDF_THRESHOLD = 50  # Characters - below this triggers OCR

# Table Extraction Settings
TABLE_CONFIG = {
    'extract_tables': True,
    'format_as_structured': True,
}

# Text Cleaning Settings
CLEANING_CONFIG = {
    'remove_duplicates': True,
    'merge_split_sentences': True,
    'max_empty_lines': 2,
    'max_line_length_for_merge': 100,
}

# Resume Validation Keywords
RESUME_KEYWORDS = [
    "education",
    "experience",
    "skills",
    "projects",
    "internship",
    "summary",
    "contact",
    "objective",
    "work",
    "employment",
    "qualification",
    "profile",
    "career",
    "professional"
]

# Minimum keywords required for resume validation
MIN_RESUME_KEYWORDS = 2

# Supported file extensions
SUPPORTED_EXTENSIONS = {
    'pdf': ['.pdf'],
    'docx': ['.docx', '.doc'],
    'txt': ['.txt'],
    'image': ['.png', '.jpg', '.jpeg', '.bmp', '.tiff', '.gif']
}

# Output formatting
OUTPUT_CONFIG = {
    'show_sections': True,  # Show section headers for tables/images
    'section_separator': '=' * 50,
}
