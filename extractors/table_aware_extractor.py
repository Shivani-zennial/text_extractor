import pdfplumber

def extract_with_table_awareness(file_path):
    """
    Extract text from PDF using positional word extraction.
    Reads text naturally from top to bottom, left to right.
    """
    text = ""
    
    with pdfplumber.open(file_path) as pdf:
        for page in pdf.pages:
            # Extract words with positions
            words = page.extract_words(
                x_tolerance=3,
                y_tolerance=3,
                keep_blank_chars=False
            )
            
            if not words:
                continue
            
            # Sort by vertical position first (top to bottom), then horizontal (left to right)
            words_sorted = sorted(words, key=lambda w: (round(w['top'], 0), w['x0']))
            
            # Group words into lines based on vertical position
            lines = []
            current_line = []
            current_y = None
            y_tolerance = 5
            
            for word in words_sorted:
                word_y = round(word['top'], 0)
                
                if current_y is None:
                    current_y = word_y
                    current_line = [word['text']]
                elif abs(word_y - current_y) <= y_tolerance:
                    current_line.append(word['text'])
                else:
                    if current_line:
                        lines.append(' '.join(current_line))
                    current_line = [word['text']]
                    current_y = word_y
            
            if current_line:
                lines.append(' '.join(current_line))
            
            text += '\n'.join(lines) + "\n\n"
    
    return text
