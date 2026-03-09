import fitz
import pdfplumber

def extract_two_column(file_path):
    full_text = ""
    
    # First try to extract tables with pdfplumber
    try:
        with pdfplumber.open(file_path) as pdf:
            for page in pdf.pages:
                tables = page.extract_tables()
                if tables:
                    for table in tables:
                        if not table or len(table) == 0:
                            continue
                        
                        num_cols = len(table[0]) if table else 0
                        
                        # Read column by column
                        for col_idx in range(num_cols):
                            for row in table:
                                if col_idx < len(row):
                                    cell = row[col_idx]
                                    if cell and cell.strip():
                                        cell_text = ' '.join(cell.split())
                                        full_text += cell_text + "\n"
                    full_text += "\n"
    except:
        pass
    
    # Then extract two-column layout text
    doc = fitz.open(file_path)

    for page in doc:
        blocks = page.get_text("blocks")
        page_width = page.rect.width
        middle = page_width / 2

        left_column = []
        right_column = []

        for block in blocks:
            x0, y0, x1, y1, text, *_ = block
            text = text.strip()

            if not text:
                continue

            if x0 < middle:
                left_column.append((y0, text))
            else:
                right_column.append((y0, text))

        # sort top → bottom
        left_column.sort(key=lambda x: x[0])
        right_column.sort(key=lambda x: x[0])

        # merge columns
        for _, t in left_column:
            full_text += t + "\n"

        for _, t in right_column:
            full_text += t + "\n"

    return full_text