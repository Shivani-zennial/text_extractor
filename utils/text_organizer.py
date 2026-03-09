import re

# Define section order
SECTION_ORDER = [
    'header',
    'summary',
    'contact',
    'skills',
    'education',
    'languages',
    'experience',
    'projects'
]

# Section keywords for detection
SECTION_KEYWORDS = {
    'header': [],  # First few lines
    'summary': ['summary', 'profile', 'about', 'objective', 'overview'],
    'contact': ['contact', 'email', 'phone', 'address', 'location', 'linkedin'],
    'skills': ['skills', 'technical skills', 'technologies', 'expertise', 'competencies'],
    'education': ['education', 'academic', 'qualification', 'degree', 'university', 'college'],
    'languages': ['languages', 'language proficiency'],
    'experience': ['experience', 'employment', 'work history', 'professional experience', 'career'],
    'projects': ['projects', 'portfolio', 'achievements', 'accomplishments']
}


def organize_sections(text):
    """
    Organize extracted text into logical sections.
    Returns text with sections in proper order.
    """
    if not text or not text.strip():
        return text
    
    lines = text.split('\n')
    
    # Detect sections
    sections = detect_sections(lines)
    
    # Order sections
    ordered_text = order_sections(sections)
    
    return ordered_text


def detect_sections(lines):
    """
    Detect which lines belong to which section.
    Uses keyword matching and context to identify sections.
    """
    sections = {key: [] for key in SECTION_ORDER}
    current_section = 'header'
    header_line_count = 0
    
    for i, line in enumerate(lines):
        line_lower = line.lower().strip()
        
        # Skip empty lines but add to current section
        if not line_lower:
            sections[current_section].append(line)
            continue
        
        # First 3 non-empty lines go to header
        if current_section == 'header' and line.strip():
            header_line_count += 1
            sections['header'].append(line)
            if header_line_count >= 3:
                current_section = 'summary'
            continue
        
        # Check for section headers
        section_found = False
        for section_name, keywords in SECTION_KEYWORDS.items():
            if section_name == 'header':
                continue
            
            for keyword in keywords:
                # Match keyword at start of line or as standalone word
                if (line_lower.startswith(keyword) or 
                    f" {keyword}" in f" {line_lower}" or
                    line_lower == keyword):
                    current_section = section_name
                    section_found = True
                    
                    # Add section header if it's descriptive
                    if line_lower.strip() != keyword and len(line.strip()) > len(keyword):
                        sections[current_section].append(line)
                    elif line_lower.strip() == keyword or line.strip().endswith(':'):
                        # Add formatted section header
                        sections[current_section].append(line.strip().rstrip(':'))
                    
                    break
            
            if section_found:
                break
        
        if not section_found:
            sections[current_section].append(line)
    
    return sections


def order_sections(sections):
    """
    Order sections according to SECTION_ORDER.
    Adds proper section headers and formatting.
    """
    ordered_text = ""
    
    # Section header mapping
    section_headers = {
        'header': '',  # No header for header section
        'summary': '',  # Summary usually has its own intro
        'contact': 'Contact',
        'skills': 'Skills',
        'education': 'Education',
        'languages': 'Languages',
        'experience': 'Professional Experience',
        'projects': 'Projects'
    }
    
    for section_name in SECTION_ORDER:
        section_lines = sections.get(section_name, [])
        
        if not section_lines:
            continue
        
        # Remove empty lines at start and end
        while section_lines and not section_lines[0].strip():
            section_lines.pop(0)
        while section_lines and not section_lines[-1].strip():
            section_lines.pop()
        
        if not section_lines:
            continue
        
        # Check if section already has a header
        first_line = section_lines[0].strip().lower() if section_lines else ""
        has_header = False
        
        if section_name != 'header' and section_name != 'summary':
            # Check if first line is already a section header
            keywords = SECTION_KEYWORDS.get(section_name, [])
            for keyword in keywords:
                if first_line == keyword or first_line == keyword + ':':
                    has_header = True
                    # Remove the redundant header line
                    section_lines.pop(0)
                    break
        
        # Add section text
        section_text = '\n'.join(section_lines)
        
        if section_text.strip():
            # Add section header if needed and not header/summary
            if section_name not in ['header', 'summary'] and not has_header:
                header = section_headers.get(section_name, '')
                if header:
                    ordered_text += f"{header}\n\n"
            
            ordered_text += section_text + "\n\n"
    
    return ordered_text.strip()


def remove_duplicate_lines(text):
    """
    Remove duplicate consecutive lines while preserving order.
    Uses normalized comparison to catch similar lines.
    Also removes table header lines and badly formatted table data.
    """
    if not text:
        return text
    
    lines = text.split('\n')
    seen = set()
    seen_normalized = set()
    unique_lines = []
    
    # Table header keywords to remove
    table_header_keywords = [
        'company', 'role', 'position', 'duration', 'period', 'date',
        'technologies', 'tech', 'skills', 'description', 'responsibilities',
        'title', 'location', 'key technologies'
    ]
    
    # Patterns to skip (badly formatted table data)
    skip_patterns = [
        r'^company\s*role\s*duration',  # CompanyRoleDuration header
        r'^[A-Z][a-z]+[A-Z]',  # CamelCase without spaces (like StartupXYZ followed by role)
    ]
    
    for line in lines:
        # Keep empty lines for formatting but don't track them
        if not line.strip():
            # Only add empty line if previous line wasn't empty
            if unique_lines and unique_lines[-1].strip():
                unique_lines.append(line)
            continue
        
        line_stripped = line.strip()
        line_lower = line_stripped.lower()
        
        # Skip "Professional Experience" if we've already seen it
        if line_lower == 'professional experience':
            if 'professional experience' in seen_normalized:
                continue
            seen_normalized.add('professional experience')
        
        # Check if line is a table header
        is_table_header = False
        
        # Check if it's a standalone header keyword
        if line_lower in table_header_keywords:
            is_table_header = True
        
        # Check if it's multiple header keywords concatenated
        if not is_table_header and len(line_stripped.split()) == 1:
            keyword_count = sum(1 for keyword in table_header_keywords if keyword in line_lower)
            if keyword_count >= 2:
                is_table_header = True
        
        # Check against skip patterns
        if not is_table_header:
            for pattern in skip_patterns:
                if re.match(pattern, line_lower):
                    is_table_header = True
                    break
        
        # Skip table headers and bad formats
        if is_table_header:
            continue
        
        # Skip lines that are company names followed immediately by role (no spacing)
        # Example: "StartupXYZSoftware Engineer" or "TechCorpSenior Backend Engineer"
        if re.match(r'^[A-Z][a-zA-Z]+[A-Z][a-z]+\s+[A-Z]', line_stripped):
            # This looks like CompanyNameRole format - skip it
            continue
        
        # Skip lines with role/duration/tech all on one line (badly formatted)
        if "role:" not in line_lower and "duration:" not in line_lower:
            # Check if line has company, role, and year pattern (badly formatted table row)
            if re.search(r'[A-Z][a-z]+\s+[A-Z][a-z]+.*\d{4}', line_stripped) and len(line_stripped.split()) >= 4:
                # Might be a badly formatted table row - check if we have better formatted version
                words = line_stripped.split()
                if any(word.isdigit() or '–' in word or '-' in word for word in words):
                    # Has year/duration, likely a table row - skip if we have structured version
                    continue
        
        # Normalize line for comparison (remove extra spaces, lowercase)
        normalized = ' '.join(line_stripped.split()).lower()
        
        # Skip if we've seen this exact content
        if normalized in seen:
            continue
        
        seen.add(normalized)
        unique_lines.append(line_stripped)
    
    # Remove trailing empty lines
    while unique_lines and not unique_lines[-1].strip():
        unique_lines.pop()
    
    return '\n'.join(unique_lines)


def merge_sections(main_text, table_text, image_text):
    """
    Merge text from different sources into organized sections.
    Intelligently combines main text, table data, and image OCR text.
    """
    # First, let's properly structure each component
    
    # Clean and structure main text
    main_lines = main_text.strip().split('\n') if main_text.strip() else []
    
    # Clean and structure table text
    table_lines = table_text.strip().split('\n') if table_text.strip() else []
    
    # Clean and structure image text
    image_lines = image_text.strip().split('\n') if image_text.strip() else []
    
    # Build structured output
    structured_lines = []
    
    # Add main text lines
    structured_lines.extend(main_lines)
    
    # Add Professional Experience section with table data
    if table_lines:
        structured_lines.append("")  # Empty line
        structured_lines.append("Professional Experience")
        structured_lines.append("")  # Empty line
        structured_lines.extend(table_lines)
    
    # Add Projects section with image data
    if image_lines:
        structured_lines.append("")  # Empty line
        structured_lines.append("Projects")
        structured_lines.append("")  # Empty line
        structured_lines.extend(image_lines)
    
    # Join into single text
    combined = '\n'.join(structured_lines)
    
    # Organize into proper section order
    organized = organize_sections(combined)
    
    # Remove duplicates
    final = remove_duplicate_lines(organized)
    
    return final
