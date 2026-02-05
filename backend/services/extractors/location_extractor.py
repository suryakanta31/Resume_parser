import spacy
from typing import Dict, Optional
import re

# Load spaCy model (shared instance ideally, but loading here for safety)
try:
    nlp = spacy.load("en_core_web_sm")
except:
    nlp = None

def extract_location(text: str) -> Dict[str, Optional[str]]:
    """
    Extracts location (City, State, Country) from text.
    Uses spaCy NER (GPE) and heuristics.
    """
    location = {
        "city": None,
        "state": None,
        "country": None
    }
    
    if not nlp:
        return location

    # Heuristic: Location is usually at the top (header)
    # Check first 10-15 lines
    lines = text.split('\n')[:15]
    header_text = "\n".join(lines)
    
    doc = nlp(header_text)
    
    # Collect all GPE (Geopolitical Entity) entities
    # Filter them immediately against blacklist
    raw_gpes = [ent.text for ent in doc.ents if ent.label_ == "GPE"]
    
    # Blacklist common tech terms that might look like locations
    BLACKLIST_TERMS = {
        "spring boot", "react js", "node js", "vue js", "angular js", "java script", "javascript", "typescript",
        "node.js", "react.js", "vue.js", "angular.js", "next.js", "nuxt.js", "express.js",
        "google cloud", "aws", "azure", "erc20", "erc721", "solidity", "blockchain",
        "sql", "sq", "html", "css", "python", "java", "react", "programming", "developer", "software", "engineer",
        "unit testing", "integration testing", "system testing", "qa", "quality assurance", "testing",
        "uk", "us", "usa", "india", "canada", "germany" # Countries should be countries, not cities, but sometimes "UK" is detected as city if GPE logic is loose
    }
    
    gpes = [g for g in raw_gpes if g.lower() not in BLACKLIST_TERMS]
    
    if not gpes:
        return location

    # Try to parse "City, State" pattern from the extracted entities or raw text lines
    for line in lines:
        # Regex for "City, State" or "City, State, Zip"
        # Matches: San Francisco, CA | New York, NY 10001
        match = re.search(r'([A-Z][a-zA-Z\s]+),\s?([A-Z]{2})', line)
        if match:
            city_candidate = match.group(1).strip()
            state_candidate = match.group(2).strip()
            
            # Validation: Block if city is in blacklist
            if city_candidate.lower() in BLACKLIST_TERMS:
                continue
                
            location["city"] = city_candidate
            location["state"] = state_candidate
            break
            
    # If regex failed, fall back to first found GPE as city/state
    if not location["city"] and gpes:
        location["city"] = gpes[0]
        if len(gpes) > 1:
            # Check if second GPE looks like a state/country
            location["state"] = gpes[1]
            
    # Simple Country Detection (can be expanded)
    countries = ["USA", "United States", "India", "UK", "Canada", "Germany", "France"]
    for country in countries:
        if country.lower() in header_text.lower():
            location["country"] = country
            break
            
    # Refine: If "San Francisco, CA" -> Country is implicitly USA
    if location["state"] in ["CA", "NY", "TX", "WA", "MA"] and not location["country"]:
        location["country"] = "USA"
        
    return location
