import re

def clean_text(text):
    """
    Clean and normalize extracted text with enhanced resume-specific processing.
    
    Improvements:
    - Normalize whitespace
    - Remove duplicate lines
    - Fix broken words and fragments
    - Merge split sentences intelligently
    - Handle resume-specific patterns
    - Fix common OCR errors
    """
    if not text:
        return ""

    # Fix common OCR and extraction errors FIRST
    text = fix_common_errors(text)

    # Normalize line endings
    text = text.replace("\r\n", "\n")
    text = text.replace("\r", "\n")

    # Remove multiple spaces and tabs
    text = re.sub(r"[ \t]+", " ", text)

    # Remove spaces at start/end of lines
    lines = text.split("\n")
    lines = [line.strip() for line in lines]

    # Remove duplicate consecutive lines
    cleaned_lines = []
    prev_line = None
    for line in lines:
        if line != prev_line:
            cleaned_lines.append(line)
            prev_line = line

    # Fix broken fragments and merge split sentences
    merged_lines = []
    i = 0
    while i < len(cleaned_lines):
        current_line = cleaned_lines[i]
        
        # Skip empty lines
        if not current_line:
            merged_lines.append(current_line)
            i += 1
            continue
        
        # Check if line should be merged with next
        if i + 1 < len(cleaned_lines):
            next_line = cleaned_lines[i + 1]
            
            # Don't merge if next line is empty
            if not next_line:
                merged_lines.append(current_line)
                i += 1
                continue
            
            # Check if current line is a broken fragment
            is_fragment = should_merge_lines(current_line, next_line)
            
            if is_fragment:
                # Merge with appropriate spacing
                separator = " " if not current_line.endswith(":") else ""
                merged_lines.append(current_line + separator + next_line)
                i += 2
                continue
        
        merged_lines.append(current_line)
        i += 1

    # Join lines
    text = "\n".join(merged_lines)

    # Limit consecutive empty lines to max 2
    text = re.sub(r"\n{3,}", "\n\n", text)

    # Remove leading/trailing whitespace
    text = text.strip()

    return text


def should_merge_lines(current_line, next_line):
    """
    Determine if two lines should be merged based on resume-specific heuristics.
    
    Returns True if lines should be merged.
    """
    # Don't merge if current line ends with punctuation
    if current_line[-1] in '.!?:;':
        return False
    
    # Don't merge if next line starts with uppercase (likely new section/item)
    if next_line[0].isupper() and len(current_line) > 50:
        return False
    
    # Don't merge if next line looks like a label (ends with colon or contains colon)
    if ':' in next_line and len(next_line) < 50:
        return False
    
    # Don't merge if current line looks like a section header
    section_keywords = ['contact', 'email', 'skills', 'education', 'experience', 'projects', 'summary', 'languages']
    if any(keyword in current_line.lower() for keyword in section_keywords) and len(current_line) < 50:
        return False
    
    # Merge if current line is short and ends with lowercase (fragment)
    if len(current_line) < 50 and current_line[-1].islower():
        return True
    
    # Merge if current line doesn't end with punctuation and next line doesn't start with uppercase
    if not current_line[-1] in '.!?:;,' and not next_line[0].isupper() and len(current_line) < 100:
        return True
    
    # Merge if it looks like a broken technology list
    tech_keywords = ['python', 'java', 'javascript', 'react', 'node', 'sql', 'aws', 'docker', 'kubernetes']
    if any(tech in current_line.lower() for tech in tech_keywords) and any(tech in next_line.lower() for tech in tech_keywords):
        if ',' in current_line or ',' in next_line:
            return True
    
    return False


def fix_common_errors(text):
    """
    Fix common OCR and extraction errors specific to resumes.
    """
    # Fix repeated/broken technology names (most aggressive fixes first)
    text = re.sub(r'PostgreSQLSQLSQL', 'PostgreSQL', text)
    text = re.sub(r'PostgreSQLSQL', 'PostgreSQL', text)
    text = re.sub(r'Dockerer+', 'Docker', text)
    text = re.sub(r'Docker+', 'Docker', text)
    text = re.sub(r'MySQLQL', 'MySQL', text)
    text = re.sub(r'MongoDBDB', 'MongoDB', text)
    text = re.sub(r'Node\.jsjs', 'Node.js', text)
    text = re.sub(r'ReactJS', 'React', text)
    
    # Fix broken technology names
    fixes = {
        'Postgre SQL': 'PostgreSQL',
        'Postgre': 'PostgreSQL',
        'Mongo DB': 'MongoDB',
        'Node JS': 'Node.js',
        'React JS': 'React',
        'Type Script': 'TypeScript',
        'Java Script': 'JavaScript',
        ', Dock\n': ', Docker\n',
        ', Dock ': ', Docker ',
        ', Dock,': ', Docker,',
        'Kuber netes': 'Kubernetes',
        'Git Hub': 'GitHub',
        'Git Lab': 'GitLab',
    }
    
    for wrong, correct in fixes.items():
        text = text.replace(wrong, correct)
    
    # Fix email patterns (remove spaces in email addresses)
    text = re.sub(r'(\w+)\s+@\s+(\w+)', r'\1@\2', text)
    
    # Fix phone number patterns (remove excessive spaces)
    text = re.sub(r'\+\s*(\d+)\s+(\d+)', r'+\1-\2', text)
    
    # Fix date ranges (ensure proper dash)
    text = re.sub(r'(\d{4})\s*-\s*(\d{4})', r'\1–\2', text)
    text = re.sub(r'(\d{4})\s*–\s*Present', r'\1–Present', text)
    
    # Fix common word breaks
    text = re.sub(r'experi ence', 'experience', text, flags=re.IGNORECASE)
    text = re.sub(r'develop ment', 'development', text, flags=re.IGNORECASE)
    text = re.sub(r'manage ment', 'management', text, flags=re.IGNORECASE)
    
    # Remove duplicate commas
    text = re.sub(r',\s*,+', ',', text)
    
    return text