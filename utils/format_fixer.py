"""
Format Fixer - Adds proper spacing and structure to extracted text
"""

import re


def add_proper_spacing(text):
    """
    Add proper spacing between sections and fix formatting issues.
    Detects section boundaries and adds appropriate line breaks.
    """
    if not text:
        return text
    
    lines = text.split('\n')
    formatted_lines = []
    prev_line = ""
    
    # Section indicators
    section_keywords = [
        'contact', 'email', 'phone', 'skills', 'education', 'languages',
        'experience', 'professional experience', 'projects', 'summary',
        'profile', 'objective'
    ]
    
    # Company/role indicators
    role_keywords = ['engineer', 'developer', 'manager', 'analyst', 'designer', 'architect']
    
    for i, line in enumerate(lines):
        line_stripped = line.strip()
        
        if not line_stripped:
            # Keep empty lines
            if formatted_lines and formatted_lines[-1].strip():
                formatted_lines.append("")
            continue
        
        line_lower = line_stripped.lower()
        
        # Check if this line starts a new section
        is_section_start = any(keyword in line_lower for keyword in section_keywords)
        
        # Check if this is a company name (followed by role on next line)
        is_company = False
        if i + 1 < len(lines):
            next_line = lines[i + 1].strip().lower()
            if any(keyword in next_line for keyword in role_keywords):
                is_company = True
        
        # Check if previous line was a section or company
        prev_was_section = any(keyword in prev_line.lower() for keyword in section_keywords) if prev_line else False
        
        # Add spacing before section starts
        if is_section_start and formatted_lines and formatted_lines[-1].strip():
            formatted_lines.append("")
        
        # Add spacing before company name
        if is_company and formatted_lines and formatted_lines[-1].strip() and not prev_was_section:
            formatted_lines.append("")
        
        formatted_lines.append(line_stripped)
        prev_line = line_stripped
    
    return '\n'.join(formatted_lines)


def fix_concatenated_words(text):
    """
    Fix words that are concatenated without spaces or incomplete.
    Examples: "andcloud" -> "and cloud", "Dock" -> "Docker"
    """
    if not text:
        return text
    
    # Fix repeated SQL patterns
    text = re.sub(r'(PostgreSQL|MySQL|SQL)(SQL)+', r'\1', text)
    text = re.sub(r'Docker(er)+', 'Docker', text)
    text = re.sub(r'MongoDB(DB)+', 'MongoDB', text)
    
    # Common concatenation and incomplete word fixes
    fixes = {
        'andcloud': 'and cloud',
        'anddata': 'and data',
        'andsystems': 'and systems',
        ', Dock\n': ', Docker\n',  # Dock at end of line
        ', Dock ': ', Docker ',     # Dock with space after
        ', Dock,': ', Docker,',     # Dock in list
        'PostgreSQL, Dock': 'PostgreSQL, Docker',  # Specific case
        'Postgre': 'PostgreSQL',
        ',AWS': ', AWS',  # Missing space before AWS
        'AWSCloud': 'AWS Cloud',
    }
    
    for wrong, correct in fixes.items():
        text = text.replace(wrong, correct)
    
    # Fix "Dock" when it appears at the end of a technologies list
    text = re.sub(r'Docker,\s*Dock\b', 'Docker', text)  # Remove duplicate Dock after Docker
    text = re.sub(r',\s*Dock\b(?!\w)', ', Docker', text)  # Dock at end of list
    
    # Remove duplicate technologies in same line
    lines = text.split('\n')
    cleaned_lines = []
    for line in lines:
        if ',' in line:
            # Split by comma, remove duplicates while preserving order
            parts = [p.strip() for p in line.split(',')]
            seen = set()
            unique_parts = []
            for part in parts:
                part_lower = part.lower()
                if part_lower not in seen and part:
                    seen.add(part_lower)
                    unique_parts.append(part)
            line = ', '.join(unique_parts)
        cleaned_lines.append(line)
    
    text = '\n'.join(cleaned_lines)
    
    return text


def ensure_section_headers(text):
    """
    Ensure all major sections have proper headers.
    """
    if not text:
        return text
    
    lines = text.split('\n')
    result_lines = []
    
    # Track which sections we've seen
    seen_sections = set()
    
    # Section patterns to detect
    section_patterns = {
        'contact': r'(email|phone|location):',
        'skills': r'(python|javascript|java|react|node)',
        'education': r'(b\.tech|m\.tech|bachelor|master|university|college)',
        'languages': r'(english|hindi|spanish|french|german).*\(.*\)',
        'experience': r'(role:|duration:|technologies:)',
        'projects': r'(built|designed|implemented|developed|created)'
    }
    
    i = 0
    while i < len(lines):
        line = lines[i].strip()
        line_lower = line.lower()
        
        # Check if we're entering a new section
        for section, pattern in section_patterns.items():
            if section not in seen_sections and re.search(pattern, line_lower):
                # Add section header if not already present
                if i > 0 and result_lines:
                    # Check if previous line is already a header
                    prev_line = result_lines[-1].strip().lower()
                    if section not in prev_line:
                        # Add proper header
                        if result_lines[-1].strip():
                            result_lines.append("")
                        
                        header_map = {
                            'contact': 'Contact',
                            'skills': 'Skills',
                            'education': 'Education',
                            'languages': 'Languages',
                            'experience': 'Professional Experience',
                            'projects': 'Projects'
                        }
                        result_lines.append(header_map.get(section, section.title()))
                        result_lines.append("")
                
                seen_sections.add(section)
                break
        
        result_lines.append(line)
        i += 1
    
    return '\n'.join(result_lines)


def clean_output(text):
    """
    Main function to clean and format the output.
    Applies all formatting fixes.
    """
    if not text:
        return text
    
    # Fix concatenated words
    text = fix_concatenated_words(text)
    
    # Add proper spacing
    text = add_proper_spacing(text)
    
    # Ensure section headers
    text = ensure_section_headers(text)
    
    # Remove excessive empty lines
    text = re.sub(r'\n{3,}', '\n\n', text)
    
    # Remove trailing whitespace
    text = text.strip()
    
    return text
