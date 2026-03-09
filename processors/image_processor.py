from extractors.image_ocr_extractor import extract_text_from_image_file


def process_image(file_path):
    """
    Process image files using PaddleOCR.
    """
    print("Running OCR on image...")
    return extract_text_from_image_file(file_path)