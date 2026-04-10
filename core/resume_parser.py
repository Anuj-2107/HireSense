# resume_parser.py
import os
import re

# Compiled regex patterns for performance
_cid_pattern = re.compile(r'\(cid:\d+\)')
_garbage_pattern = re.compile(r'[\x00-\x08\x0B-\x0C\x0E-\x1F\x7F-\x9F]')
_space_pattern = re.compile(r' +')
_newline_pattern = re.compile(r'\n{3,}')

def clean_text(text, is_pdf: bool = False):
    """
    Remove unwanted characters from extracted text (e.g., CID characters from PDF extraction).
    Only cleans aggressively for PDFs; TXT files are skipped for speed.
    """
    if not is_pdf:
        # Minimal cleaning for TXT/DOCX
        text = _newline_pattern.sub('\n\n', text)
        return text.strip()
    
    # Full cleaning for PDFs
    text = _cid_pattern.sub('', text)
    text = _garbage_pattern.sub('', text)
    text = _space_pattern.sub(' ', text)
    text = _newline_pattern.sub('\n\n', text)
    return text.strip()

def parse_resume(filepath):
    """
    Parse PDF, TXT, DOCX files. Returns dict with structured fields.
    """
    ext = os.path.splitext(filepath)[1].lower()
    text = ""

    try:
        if ext == ".pdf":
            import pdfplumber
            with pdfplumber.open(filepath) as pdf:
                for page in pdf.pages:
                    ptext = page.extract_text()
                    if ptext:
                        text += ptext + "\n"
            is_pdf = True
        elif ext == ".txt":
            with open(filepath, "r", encoding="utf-8", errors="ignore") as f:
                text = f.read()
            is_pdf = False
        elif ext == ".docx":
            from docx import Document
            doc = Document(filepath)
            paragraphs = [p.text for p in doc.paragraphs if p.text and p.text.strip()]
            text = "\n".join(paragraphs)
            is_pdf = False
        else:
            with open(filepath, "r", encoding="utf-8", errors="ignore") as f:
                text = f.read()
            is_pdf = False
    except Exception as e:
        raise

    # Clean the extracted text (optimize for PDF vs text files)
    text = clean_text(text, is_pdf=is_pdf)
    
    # Section-aware parsing (basic heuristic-based splitting)
    sections = extract_sections(text)
    
    return {
        "text": text,
        "sections": sections
    }

# Precompile regex patterns for performance
_header_patterns = {
    "experience": re.compile(r"\b(EXPERIENCE|WORK EXPERIENCE|EMPLOYMENT|WORK HISTORY|PROFESSIONAL EXPERIENCE)\b", re.IGNORECASE),
    "education": re.compile(r"\b(EDUCATION|ACADEMIC BACKGROUND|QUALIFICATIONS)\b", re.IGNORECASE),
    "skills": re.compile(r"\b(SKILLS|TECHNICAL SKILLS|CORE COMPETENCIES|EXPERTISE)\b", re.IGNORECASE),
    "projects": re.compile(r"\b(PROJECTS|ACADEMIC PROJECTS|PERSONAL PROJECTS)\b", re.IGNORECASE),
    "languages": re.compile(r"\b(LANGUAGES)\b", re.IGNORECASE),
    "certifications": re.compile(r"\b(CERTIFICATIONS|COURSES|AWARDS)\b", re.IGNORECASE)
}

def extract_sections(text):
    
    # Sort headers by their first occurrence in the text
    found_sections = []
    for section_name, pattern in _header_patterns.items():
        match = pattern.search(text)
        if match:
            found_sections.append((match.start(), section_name))
    
    found_sections.sort()
    
    sections = {
        "experience": "",
        "education": "",
        "skills": "",
        "projects": "",
        "misc": ""
    }
    
    if not found_sections:
        sections["misc"] = text
        return sections

    # Extract text between headers
    for i in range(len(found_sections)):
        start_idx, section_name = found_sections[i]
        end_idx = found_sections[i+1][0] if i+1 < len(found_sections) else len(text)
        
        # Extract content after the header (which is usually on its own line)
        content = text[start_idx:end_idx].strip()
        # Remove the header line itself
        lines = content.split('\n')
        if len(lines) > 1:
            sections[section_name] = '\n'.join(lines[1:]).strip()
        else:
            sections[section_name] = content

    # Anything before the first section is likely contact info or intro
    if found_sections[0][0] > 0:
        sections["intro"] = text[:found_sections[0][0]].strip()

    return sections
