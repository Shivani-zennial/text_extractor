import fitz

def detect_and_reconstruct_layout(file_path):
    """
    Detect multi-column layouts and reconstruct text in proper reading order.
    Uses bounding boxes to sort text blocks: top → left column → right column.
    
    Enhanced algorithm:
    - Detects 1, 2, or 3 column layouts
    - Uses adaptive column boundaries
    - Handles mixed layouts (header spanning columns)
    - Preserves reading order within columns
    """
    doc = fitz.open(file_path)
    full_text = ""
    
    for page_num, page in enumerate(doc):
        blocks = page.get_text("blocks")
        
        if not blocks:
            continue
        
        # Get page dimensions
        page_width = page.rect.width
        page_height = page.rect.height
        
        # Filter out very small blocks (noise)
        blocks = [b for b in blocks if len(b[4].strip()) > 2]
        
        if not blocks:
            continue
        
        # Detect column layout
        num_columns, column_boundaries = detect_columns_adaptive(blocks, page_width)
        
        if num_columns == 1:
            # Single column - simple top to bottom
            sorted_blocks = sorted(blocks, key=lambda b: (b[1], b[0]))  # Sort by y0, then x0
            for block in sorted_blocks:
                text = block[4].strip()
                if text:
                    full_text += text + "\n"
        
        elif num_columns == 2:
            # Two columns - handle header + columns
            left_blocks = []
            right_blocks = []
            header_blocks = []
            
            middle = column_boundaries[0] if column_boundaries else page_width / 2
            
            for block in blocks:
                x0, y0, x1, y1, text, *_ = block
                text = text.strip()
                if not text:
                    continue
                
                # Check if block spans both columns (header)
                block_width = x1 - x0
                if block_width > page_width * 0.7:  # Spans more than 70% of page
                    header_blocks.append((y0, text))
                else:
                    # Determine which column
                    block_center = (x0 + x1) / 2
                    if block_center < middle:
                        left_blocks.append((y0, x0, text))
                    else:
                        right_blocks.append((y0, x0, text))
            
            # Sort header blocks by y position
            header_blocks.sort(key=lambda x: x[0])
            
            # Sort each column by y position, then x position
            left_blocks.sort(key=lambda x: (x[0], x[1]))
            right_blocks.sort(key=lambda x: (x[0], x[1]))
            
            # Add header first
            for _, text in header_blocks:
                full_text += text + "\n"
            
            if header_blocks:
                full_text += "\n"
            
            # Add left column
            for _, _, text in left_blocks:
                full_text += text + "\n"
            
            full_text += "\n"
            
            # Add right column
            for _, _, text in right_blocks:
                full_text += text + "\n"
        
        else:
            # Three or more columns
            columns = distribute_blocks_to_columns_adaptive(blocks, page_width, num_columns, column_boundaries)
            
            for column in columns:
                column.sort(key=lambda x: (x[0], x[1]))  # Sort by y, then x
                for _, _, text in column:
                    full_text += text + "\n"
                full_text += "\n"
        
        full_text += "\n"
    
    doc.close()
    return full_text


def detect_columns_adaptive(blocks, page_width):
    """
    Detect number of columns using adaptive clustering algorithm.
    Returns (num_columns, column_boundaries)
    
    Algorithm:
    1. Extract x-centers of all blocks
    2. Cluster x-centers to find column positions
    3. Determine column boundaries
    """
    if not blocks:
        return 1, []
    
    # Get x-centers of all blocks (excluding full-width blocks)
    x_centers = []
    for block in blocks:
        x0, y0, x1, y1, text, *_ = block
        if text.strip():
            block_width = x1 - x0
            # Exclude blocks that span most of the page (headers)
            if block_width < page_width * 0.7:
                x_centers.append((x0 + x1) / 2)
    
    if not x_centers or len(x_centers) < 3:
        return 1, []
    
    # Sort x-centers
    x_centers.sort()
    
    # Find gaps in x-centers to identify column boundaries
    gaps = []
    for i in range(len(x_centers) - 1):
        gap = x_centers[i + 1] - x_centers[i]
        if gap > page_width * 0.15:  # Significant gap (15% of page width)
            gaps.append((gap, (x_centers[i] + x_centers[i + 1]) / 2))
    
    # Sort gaps by size
    gaps.sort(reverse=True)
    
    # Determine number of columns based on gaps
    if not gaps:
        return 1, []
    
    if len(gaps) >= 2 and gaps[1][0] > page_width * 0.15:
        # Three columns
        boundaries = sorted([gaps[0][1], gaps[1][1]])
        return 3, boundaries
    elif len(gaps) >= 1:
        # Two columns
        return 2, [gaps[0][1]]
    
    return 1, []


def distribute_blocks_to_columns_adaptive(blocks, page_width, num_columns, column_boundaries):
    """
    Distribute blocks into columns based on adaptive boundaries.
    """
    columns = [[] for _ in range(num_columns)]
    
    for block in blocks:
        x0, y0, x1, y1, text, *_ = block
        text = text.strip()
        if not text:
            continue
        
        block_center = (x0 + x1) / 2
        
        # Determine column based on boundaries
        column_idx = 0
        for i, boundary in enumerate(column_boundaries):
            if block_center >= boundary:
                column_idx = i + 1
        
        columns[column_idx].append((y0, x0, text))
    
    return columns
