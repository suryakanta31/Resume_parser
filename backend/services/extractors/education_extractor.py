import re
from typing import List, Dict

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
                "degree": degree_part.strip(),
                "institution": institution_guess.strip(), 
                "year": int(year_match.group(0)) if year_match else None
            }
        elif current_degree:
            # If we don't have an institution yet, grab this line
            if not current_degree["institution"]:
                # Check if it's just a year
                year_match = re.search(r'\b(19|20)\d{2}\b', line)
                if year_match and len(line) < 10:
                    current_degree["year"] = int(year_match.group(0))
                else:
                    current_degree["institution"] = line
            # Else, maybe we are just looking for a year if missing
            elif not current_degree["year"]:
                year_match = re.search(r'\b(19|20)\d{2}\b', line)
                if year_match:
                    current_degree["year"] = int(year_match.group(0))

    if current_degree:
        degrees.append(current_degree)
        
    # Validation & Deduplication
    unique_degrees = []
    seen = set()
    
    for d in degrees:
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
