import re

SECTIONS_KEYWORDS = {
    "summary": ["professional summary", "summary", "objective", "about me", "profile"],
    "experience": ["work experience", "experience", "employment history", "work history", "career history", "professional experience", "employment"],
    "education": ["education", "academic qualification", "qualifications", "academic background"],
    "skills": ["skills", "technical skills", "technologies", "core competencies", "competencies"],
    "projects": ["projects", "personal projects", "academic projects"],
}

def detect_sections(text: str) -> dict:
    """
    Splits the raw text into sections based on keywords.
    Returns a dictionary mapping section names to their content.
    """
    sections = {k: "" for k in SECTIONS_KEYWORDS.keys()}
    sections["uncategorized"] = ""
    
    # Split text by lines
    lines = text.split('\n')
    
    current_section = "uncategorized"
    
    for line in lines:
        clean_line = line.strip().lower()
        
        # Normalization for "W O R K  E X P E R I E N C E"
        if len(clean_line) > 5 and len(clean_line) < 50 and " " in clean_line:
             normalized = clean_line.replace(" ", "")
             # Check if normalization matches any keyword
             for section, keywords in SECTIONS_KEYWORDS.items():
                 # Check against keywords with spaces removed
                 if any(normalized == k.replace(" ", "") for k in keywords):
                     clean_line = normalized # Treat as if it was normal
                     break
        
        # Check if line is a section header
        found_section = None
        for section, keywords in SECTIONS_KEYWORDS.items():
            # Strict match or Startswith for robustness
            if any(clean_line == k or clean_line.startswith(k + " ") or (k in clean_line and len(clean_line) < 60) for k in keywords):
                # Heuristic: Header lines are usually short but allow for some decorations
                 if len(clean_line) < 80: 
                    found_section = section
                    break
        
        if found_section:
            current_section = found_section
            continue # Don't add header to the section content
            
        sections[current_section] += line + "\n"
        
    return sections
