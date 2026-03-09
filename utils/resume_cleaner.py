"""
Resume-specific text cleaning and organization.
Handles complex deduplication and formatting issues.
"""

import re


def clean_resume_text(text):
    """
    Comprehensive resume text cleaning.
    
    Steps:
    1. Fix broken words and patterns
    2. Parse into structured sections
    3. Deduplicate content
    4. Reorganize in proper order
    5. Format output
    """
    if not text:
        return ""
    
    # Step 1: Fix broken words and patterns
    text = fix_broken_patterns(text)
    
    # Step 2: Parse into sections
    sections = parse_resume_sections(text)
    
    # Step 3: Deduplicate within sections
    sections = deduplicate_sections(sections)
    
    # Step 4: Format and return
    return format_resume_output(sections)


def fix_broken_patterns(text):
    """Fix common broken patterns in extracted text"""
    
    # Fix repeated SQL/DB patterns
    text = re.sub(r'PostgreSQL(SQL)+', 'PostgreSQL', text)
    text = re.sub(r'MySQL(SQL)+', 'MySQL', text)
    text = re.sub(r'MongoDB(DB)+', 'MongoDB', text)
    text = re.sub(r'Docker(er)+', 'Docker', text)
    
    # Fix broken technology names
    text = text.replace('Node.jsjs', 'Node.js')
    text = text.replace('ReactJS', 'React')
    text = text.replace('Postgre ', 'PostgreSQL ')
    
    # Fix spacing issues
    text = re.sub(r'([a-z])([A-Z])', r'\1 \2', text)  # Add space between camelCase
    text = re.sub(r'(\d{4})–Present', r'\1–Present', text)
    
    return text


def parse_resume_sections(text):
    """Parse text into structured sections"""
    
    sections = {
        'header': [],
        'contact': [],
        'skills': [],
        'experience': [],
        'education': [],
        'languages': [],
        'projects': []
    }
    
    lines = text.split('\n')
    current_section = 'header'
    header_line_count = 0
    
    # Track experience entries to avoid duplicates
    experience_entries = {}
    
    i = 0
    while i < len(lines):
        line = lines[i].strip()
        
        if not line:
            i += 1
            continue
        
        line_lower = line.lower()
        
        # Detect section headers
        if line_lower in ['contact', 'email', 'phone']:
            current_section = 'contact'
            i += 1
            continue
        elif 'skill' in line_lower and len(line) < 30:
            current_section = 'skills'
            i += 1
            continue
        elif 'experience' in line_lower and len(line) < 40:
            current_section = 'experience'
            i += 1
            continue
        elif 'education' in line_lower and len(line) < 30:
            current_section = 'education'
            i += 1
            continue
        elif 'language' in line_lower and len(line) < 30:
            current_section = 'languages'
            i += 1
            continue
        elif 'project' in line_lower and len(line) < 30:
            current_section = 'projects'
            i += 1
            continue
        
        # Parse experience entries (Company, Role, Duration, Technologies)
        if current_section == 'experience':
            # Check if this is a company line (starts with "Company:" or is a company name)
            if line.startswith('Company:'):
                company = line.replace('Company:', '').strip()
                
                # Look ahead for Role, Duration, Technologies
                entry = {'company': company}
                j = i + 1
                while j < len(lines) and j < i + 10:
                    next_line = lines[j].strip()
                    if not next_line:
                        j += 1
                        continue
                    
                    if next_line.startswith('Role:'):
                        entry['role'] = next_line.replace('Role:', '').strip()
                    elif next_line.startswith('Duration:'):
                        entry['duration'] = next_line.replace('Duration:', '').strip()
                    elif next_line.startswith('Key Technologies:') or next_line.startswith('Technologies:'):
                        entry['technologies'] = next_line.replace('Key Technologies:', '').replace('Technologies:', '').strip()
                    elif next_line.startswith('Company:') or 'experience' in next_line.lower():
                        break
                    
                    j += 1
                
                # Add entry if not duplicate
                if company not in experience_entries:
                    experience_entries[company] = entry
                    sections['experience'].append(entry)
                
                i = j
                continue
            
            # Check if this is a standalone company name (not starting with "Company:")
            elif not line.startswith(('Role:', 'Duration:', 'Key Technologies:', 'Technologies:')):
                # Might be a company name
                company = line
                
                # Look ahead for role/duration
                entry = {'company': company}
                j = i + 1
                while j < len(lines) and j < i + 10:
                    next_line = lines[j].strip()
                    if not next_line:
                        j += 1
                        continue
                    
                    # Check if next line looks like a role
                    if any(keyword in next_line.lower() for keyword in ['engineer', 'developer', 'manager', 'analyst', 'designer']):
                        if not next_line.startswith(('Role:', 'Duration:', 'Technologies:')):
                            entry['role'] = next_line
                            j += 1
                            continue
                    
                    if next_line.startswith('Role:'):
                        entry['role'] = next_line.replace('Role:', '').strip()
                    elif next_line.startswith('Duration:'):
                        entry['duration'] = next_line.replace('Duration:', '').strip()
                    elif next_line.startswith('Key Technologies:') or next_line.startswith('Technologies:'):
                        entry['technologies'] = next_line.replace('Key Technologies:', '').replace('Technologies:', '').strip()
                    elif '–' in next_line and any(char.isdigit() for char in next_line):
                        # Looks like a duration
                        if 'duration' not in entry:
                            entry['duration'] = next_line
                    elif next_line.startswith('Company:') or 'experience' in next_line.lower():
                        break
                    
                    j += 1
                
                # Add entry if it has at least company and one other field
                if len(entry) > 1 and company not in experience_entries:
                    experience_entries[company] = entry
                    sections['experience'].append(entry)
                
                i = j
                continue
        
        # Add line to current section
        sections[current_section].append(line)
        i += 1
    
    return sections


def deduplicate_sections(sections):
    """Remove duplicates within each section"""
    
    # Deduplicate header
    if sections['header']:
        sections['header'] = list(dict.fromkeys(sections['header']))[:3]  # Keep first 3 unique lines
    
    # Deduplicate contact
    seen_contact = set()
    unique_contact = []
    for line in sections['contact']:
        line_lower = line.lower()
        if line_lower not in seen_contact:
            seen_contact.add(line_lower)
            unique_contact.append(line)
    sections['contact'] = unique_contact
    
    # Deduplicate skills (merge all, split by comma, deduplicate)
    all_skills = []
    for line in sections['skills']:
        if ',' in line:
            skills = [s.strip() for s in line.split(',')]
            all_skills.extend(skills)
        else:
            all_skills.append(line.strip())
    
    # Remove duplicates while preserving order
    seen_skills = set()
    unique_skills = []
    for skill in all_skills:
        skill_lower = skill.lower()
        if skill_lower and skill_lower not in seen_skills:
            seen_skills.add(skill_lower)
            unique_skills.append(skill)
    
    sections['skills'] = unique_skills
    
    # Experience is already deduplicated in parsing
    
    # Deduplicate other sections
    for section in ['education', 'languages', 'projects']:
        seen = set()
        unique = []
        for line in sections[section]:
            line_lower = line.lower()
            if line_lower not in seen:
                seen.add(line_lower)
                unique.append(line)
        sections[section] = unique
    
    return sections


def format_resume_output(sections):
    """Format sections into final output"""
    
    output = []
    
    # Header
    if sections['header']:
        output.extend(sections['header'])
        output.append('')
    
    # Contact
    if sections['contact']:
        output.append('Contact')
        output.extend(sections['contact'])
        output.append('')
    
    # Skills
    if sections['skills']:
        output.append('Skills')
        # Join skills with commas
        output.append(', '.join(sections['skills']))
        output.append('')
    
    # Professional Experience
    if sections['experience']:
        output.append('Professional Experience')
        output.append('')
        
        for entry in sections['experience']:
            output.append(entry.get('company', ''))
            if 'role' in entry:
                output.append(f"Role: {entry['role']}")
            if 'duration' in entry:
                output.append(f"Duration: {entry['duration']}")
            if 'technologies' in entry:
                output.append(f"Technologies: {entry['technologies']}")
            output.append('')
    
    # Education
    if sections['education']:
        output.append('Education')
        output.extend(sections['education'])
        output.append('')
    
    # Languages
    if sections['languages']:
        output.append('Languages')
        output.extend(sections['languages'])
        output.append('')
    
    # Projects
    if sections['projects']:
        output.append('Projects')
        output.extend(sections['projects'])
        output.append('')
    
    # Join and clean up
    text = '\n'.join(output)
    
    # Remove excessive empty lines
    text = re.sub(r'\n{3,}', '\n\n', text)
    
    return text.strip()
