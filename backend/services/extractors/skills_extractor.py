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
        # Use nlp.make_doc to ensure pattern tokens match how text is actually tokenized
        # This fixes issues with "C#", "Node.js", "ASP.NET" where simple split() might fail
        # if tokenizer splits them differently.
        pattern_doc = nlp.make_doc(skill["name"])
        pattern = [{"LOWER": token.text.lower()} for token in pattern_doc]
        patterns.append({"label": "SKILL", "pattern": pattern})

    ruler.add_patterns(patterns)

# Pre-compute lookup dict for O(1) access
SKILL_LOOKUP = {s["name"].lower(): s for s in SKILLS_LIST}

def extract_skills(text: str) -> List[Dict]:
    """
    Extracts skills using spaCy EntityRuler backed by skills.json.
    """
    found_skills = {}
    
    # Process text
    # Limit text length? No, skills can be anywhere. But spaCy is fast enough usually.
    doc = nlp(text)
    
    # 1. Use EntityRuler matches (SKILL label)
    for ent in doc.ents:
        if ent.label_ == "SKILL":
            skill_name_lower = ent.text.lower()
            
            # Optimized O(1) lookup
            canonical = SKILL_LOOKUP.get(skill_name_lower)
            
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
