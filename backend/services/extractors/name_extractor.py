import spacy
import re
from typing import Optional

# Load spaCy model
try:
    nlp = spacy.load("en_core_web_sm")
except OSError:
    print("Warning: en_core_web_sm not found. Downloading...")
    from spacy.cli import download
    download("en_core_web_sm")
    nlp = spacy.load("en_core_web_sm")

def extract_name(text: str) -> Optional[str]:
    """
    Extracts candidate name using Heuristics and NER.
    """
    # 1. Heuristic: Check first few lines for capitalized words (2-3 words)
    lines = text.split('\n')
    for i in range(min(5, len(lines))):
        line = lines[i].strip()
        if not line:
            continue
            
        # Skip lines with contact info or headers
        lower_line = line.lower()
        if "@" in line or "phone" in lower_line or "resume" in lower_line or "cv" in lower_line or "contact information" in lower_line:
            continue
            
        # FIX: Check for lines starting with special chars (e.g. "- Header")
        if not line[0].isalpha():
            continue
            
        # FIX: Skip generic document headers
        if "header" in lower_line or "summary" in lower_line or "page" in lower_line:
            continue
            
        # Check if line looks like a name (Title Case, 2-4 words)
        words = line.split()
        if 2 <= len(words) <= 4 and all(w[0].isupper() for w in words if w[0].isalpha()):
            # EXCLUSION: Check if it's a Job Title, not a Name
            lower_candidate = line.lower()
            job_titles = ["engineer", "developer", "manager", "consultant", "analyst", "designer", "architect", "lead", "senior", "junior", "full stack", "backend", "frontend"]
            if any(title in lower_candidate for title in job_titles):
                continue
                
            return _clean_name(line)
            
    # 2. NER Fallback
    doc = nlp(text[:2000]) # Process first 2000 chars
    for ent in doc.ents:
        if ent.label_ == "PERSON":
            return _clean_name(ent.text.strip())
            
    return None

def _clean_name(name_candidate: str) -> str:
    """Helper to clean name candidate using TextUtils"""
    from services.text_utils import TextUtils
    
    # Remove markdown
    clean = TextUtils.clean_markdown(name_candidate)
    
    # Remove label
    clean = TextUtils.clean_label(clean, ["Name", "Candidate"])
    
    # Final sanity check: Remove any residual non-alpha start
    clean = re.sub(r'^[^a-zA-Z]+', '', clean)
    
    return clean.strip()
