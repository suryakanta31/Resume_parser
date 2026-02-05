import re
from typing import List, Dict
from services.text_utils import TextUtils

def extract_education(text: str) -> List[Dict]:
    """
    Parses the Education section text.
    """
    degrees = []
    
    # Keywords
    degree_keywords = ["bachelor", "master", "phd", "b.sc", "m.sc", "b.tech", "m.tech", "mba", "diploma"]
    
    lines = text.split('\n')
    current_degree = {}
    
    for line in lines:
        line = line.strip()
        if not line:
            continue
            
        line_lower = line.lower()
        
        # Check if line contains degree keyword
        if any(keyword in line_lower for keyword in degree_keywords):
            if current_degree:
                degrees.append(current_degree)
                
            # ONE-LINER CHECK: Does this line ALSO contain a year?
            year_match = re.search(r'\b(19|20)\d{2}\b', line)
            
            # Split hypothesis: "Degree at Institution", "Degree, Institution", "Degree - Institution"
            # If line is long (>60 chars), likely contains institution too.
            institution_guess = ""
            degree_part = line
            
            # Priorities for splitting
            splitters = [" at ", " from ", " - ", " – ", ","]
            
            for splitter in splitters:
                if splitter in line:
                    parts = line.split(splitter, 1)
                    degree_part = parts[0].strip()
                    institution_guess = parts[1].strip()
                    break
             
            # Clean up Year from degree/institution if present in parens e.g., (2018)
            # This is a basic cleanup
            if "(" in institution_guess and ")" in institution_guess:
                 institution_guess = re.sub(r'\(\d{4}\)', '', institution_guess).strip()
            
            if "(" in degree_part and ")" in degree_part:
                 degree_part = re.sub(r'\(\d{4}\)', '', degree_part).strip()

            # Deduplication Check
            degree_signature = (degree_part.strip(), institution_guess.strip(), int(year_match.group(0)) if year_match else None)
            
            # Need a seen_degrees set outside loop
            # But here we are appending to current_degree. 
            # We should probably collect all candidates first, then deduplicate at the end.
            current_degree = {
                "degree": TextUtils.clean_markdown(degree_part.strip()),
                "institution": TextUtils.clean_markdown(institution_guess.strip()), 
                "year": int(year_match.group(0)) if year_match else None
            }
        elif current_degree:
            # If we don't have an institution yet, grab this line
            if not current_degree["institution"]:
                # Check if it's just a year
                if year_match:
                    current_degree["year"] = int(year_match.group(0))
                else:
                    # If NOT a year, check if it's the Institution
                    # But FIRST, verify it's not a new Section Header (e.g. "Certifications", "Skills")
                    lower_line = line.lower()
                    SYSTEM_SECTIONS = ["certification", "certifications", "skills", "projects", "work experience", "experience", "languages", "interests"]
                    if any(sec in lower_line for sec in SYSTEM_SECTIONS) and len(lower_line) < 30:
                        # We hit a new section. This degree is done.
                        # Do NOT consume this line as institution.
                        pass
                    else:
                        current_degree["institution"] = TextUtils.clean_markdown(line)
                
            # Else, maybe we are just looking for a year if missing
            elif not current_degree["year"]:
                year_match = re.search(r'\b(19|20)\d{2}\b', line)
                if year_match:
                    # Heuristic: If line contains a year and is reasonably short < 30 chars, assume it's the year line
                    # even if it has other junk chars.
                    if len(line.strip()) < 30:
                        current_degree["year"] = int(year_match.group(0))

    if current_degree:
        degrees.append(current_degree)
        
    # Validation & Deduplication
    unique_degrees = []
    seen = set()
    
    for d in degrees:
        # POST-PROCESSING: Check if Institution contains the year (e.g. "University | 2015")
        if not d["year"] and d["institution"]:
            # Check for year range or single year at end of string
            # Matches: " | 2015", " - 2011-2015", " 2015"
            inst_text = d["institution"]
            year_match = re.search(r'\b(19|20)\d{2}\b', inst_text)
            if year_match:
                d["year"] = int(year_match.group(0))
                # Clean the year from institution
                # Remove the year and any preceding separators like "|", "-", ",", "–"
                clean_inst = re.sub(r'[\s|,\-–—]+\b(19|20)\d{2}\b.*', '', inst_text)
                d["institution"] = clean_inst.strip()

        # Normalize
        d_name = d["degree"].lower()
        d_inst = d["institution"].lower() if d["institution"] else ""
        d_year = str(d["year"]) if d["year"] else ""
        
        sig = (d_name, d_inst, d_year)
        if sig in seen:
            continue
        seen.add(sig)
        unique_degrees.append(d)
        
    return unique_degrees
