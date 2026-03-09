import pdfplumber

def extract_tables_from_pdf(file_path):
    """
    Extract tables from PDF and convert to structured readable text.
    Returns formatted text with table content.
    """
    text = ""
    
    try:
        with pdfplumber.open(file_path) as pdf:
            for page_num, page in enumerate(pdf.pages):
                tables = page.extract_tables()
                
                if not tables:
                    continue
                
                for table_idx, table in enumerate(tables):
                    if not table or len(table) == 0:
                        continue
                    
                    # Process table into readable format
                    formatted_table = format_table_to_text(table)
                    text += formatted_table + "\n\n"
    
    except Exception as e:
        print(f"Table extraction error: {e}")
        return ""
    
    return text


def format_table_to_text(table):
    """
    Convert table rows into structured readable text.
    Handles professional experience tables, skills tables, etc.
    """
    if not table or len(table) == 0:
        return ""
    
    formatted_text = ""
    headers = table[0] if table else []
    
    # Check if first row is header
    is_header_row = all(cell and cell.strip() for cell in headers if cell)
    
    if is_header_row and len(table) > 1:
        # Process as structured table with headers
        for row_idx in range(1, len(table)):
            row = table[row_idx]
            
            # Skip empty rows
            if not any(cell and cell.strip() for cell in row):
                continue
            
            # Create structured entry
            for col_idx, cell in enumerate(row):
                if cell and cell.strip():
                    cell_text = ' '.join(cell.split())
                    
                    # Add header label if available
                    if col_idx < len(headers) and headers[col_idx]:
                        header = headers[col_idx].strip()
                        formatted_text += f"{header}: {cell_text}\n"
                    else:
                        formatted_text += f"{cell_text}\n"
            
            formatted_text += "\n"
    
    else:
        # Process as simple table without clear headers
        for row in table:
            if not any(cell and cell.strip() for cell in row):
                continue
            
            row_text = []
            for cell in row:
                if cell and cell.strip():
                    cell_text = ' '.join(cell.split())
                    row_text.append(cell_text)
            
            if row_text:
                formatted_text += ' – '.join(row_text) + "\n"
    
    return formatted_text.strip()


def has_tables(file_path):
    """
    Check if PDF contains tables.
    """
    try:
        with pdfplumber.open(file_path) as pdf:
            for page in pdf.pages:
                tables = page.extract_tables()
                if tables:
                    return True
        return False
    except:
        return False
