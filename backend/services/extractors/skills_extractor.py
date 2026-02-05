import re
from typing import List, Dict

import json
import os
import spacy
from spacy.pipeline import EntityRuler

# Load spaCy model
try:
    nlp = spacy.load("en_core_web_sm")
except:
    nlp = spacy.blank("en") # Fallback

# Load Skills Database
SKILLS_DB_PATH = os.path.join(os.path.dirname(__file__), "..", "..", "data", "skills.json")
SKILLS_LIST = []

try:
    with open(SKILLS_DB_PATH, "r", encoding="utf-8") as f:
        SKILLS_DATA = json.load(f)
        # SKILLS_DATA is list of dicts: {"name": "Python", "category": "Programming Languages"}
        SKILLS_LIST = SKILLS_DATA
except Exception as e:
    print(f"Error loading skills.json: {e}")
    SKILLS_LIST = []

# Initialize Entity Ruler for fast matching
if nlp and SKILLS_LIST:
    if "entity_ruler" not in nlp.pipe_names:
        ruler = nlp.add_pipe("entity_ruler", before="ner")
    else:
        ruler = nlp.get_pipe("entity_ruler")
    
    patterns = []
    for skill in SKILLS_LIST:
        # Create case-insensitive patterns
        # For "Node.js", we want to match "node.js", "Node.js", "NODE.JS"
        # spaCy's LOWER attribute handles case-insensitive matching
        patterns.append({"label": "SKILL", "pattern": [{"LOWER": skill["name"].lower()}]})
        
        # Also handle multi-word skills like "React Native"
        if " " in skill["name"]:
            tokens = skill["name"].split()
            token_patterns = [{"LOWER": t.lower()} for t in tokens]
            patterns.append({"label": "SKILL", "pattern": token_patterns})

    ruler.add_patterns(patterns)

def extract_skills(text: str) -> List[Dict]:
    """
    Extracts skills using spaCy EntityRuler backed by skills.json.
    """
    found_skills = {}
    
    # Process text
    doc = nlp(text)
    
    # 1. Use EntityRuler matches (SKILL label)
    for ent in doc.ents:
        if ent.label_ == "SKILL":
            skill_name_lower = ent.text.lower()
            
            # Find canonical casing and category from DB
            # This is O(N) lookup per match, but N is 1000, so it's fine. 
            # Could optimize with a lookup dict if needed.
            canonical = next((s for s in SKILLS_LIST if s["name"].lower() == skill_name_lower), None)
            
            if canonical:
                name = canonical["name"]
                category = canonical["category"]
            else:
                # Fallback (shouldn't happen if ruler is built from DB)
                name = ent.text.title() 
                category = "Uncategorized"
                
            if name in found_skills:
                found_skills[name]["count"] += 1
            else:
                found_skills[name] = {
                    "name": name,
                    "category": category,
                    "count": 1,
                    "proficiency": "intermediate" # Default
                }

    # proficiency logic
    for skill in found_skills.values():
        count = skill["count"]
        skill["proficiency"] = "expert" if count >= 5 else "advanced" if count >= 3 else "intermediate"

    return list(found_skills.values())
