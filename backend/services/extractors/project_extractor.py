from typing import List, Dict
import re

def extract_projects(text: str) -> List[Dict[str, str]]:
    """
    Extracts projects from the Projects section text.
    """
    if not text.strip():
        return []

    lines = text.split('\n')
    cleaned_lines = [line.strip() for line in lines if line.strip()]
    
    projects = []
    current_project = {}
    
    # Simple heuristic: 
    # - Lines with dates are likely headers OR
    # - Short bold-like lines are headers
    
    date_pattern = re.compile(r'\d{4}|present|ongoing', re.IGNORECASE)
    
    for i, line in enumerate(cleaned_lines):
        # Heuristic for new project start:
        # 1. Line is short (< 50 chars) AND
        # 2. (Next line has a date OR This line has a date) OR
        # 3. We are just starting and haven't found one yet.
        
        is_header = False
        
        # very simple heuristic: if it looks like a title (short, no sentences)
        if len(line) < 60 and not line.endswith('.') and not line.strip().startswith(('•', '●', '-', '*')):
             is_header = True
        
        if is_header and (not current_project or len(current_project.get("description", "")) > 20):
            # Save previous
            if current_project:
                projects.append(current_project)
                
            current_project = {
                "name": line,
                "description": ""
            }
        else:
            if current_project:
                current_project["description"] += line + " "
            elif i == 0:
                 # First line is probably a project name even if long?
                 current_project = {
                    "name": line,
                    "description": ""
                 }

    if current_project:
        projects.append(current_project)
        
    return projects
