import sys
import os

# Add backend directory to path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'backend')))

from services.extraction import clean_text
from services.extractors.location_extractor import extract_location
from services.extractors.experience_extractor import extract_experience

def test_header_cleaning():
    print("\n--- Testing Header Cleaning ---")
    dirty_text = """
    Resume Details – Page 1 1
    Senior Software Engineer
    Page 1 of 3
    Tech Solutions Pvt Ltd
    """
    
    cleaned = clean_text(dirty_text)
    print(f"Original:\n{dirty_text}")
    print(f"Cleaned:\n{cleaned}")
    
    if "Resume Details" in cleaned or "Page 1" in cleaned:
        print("FAIL: Headers not removed properly")
    else:
        print("PASS: Headers removed")

def test_location_blacklist():
    print("\n--- Testing Location Blacklist ---")
    text = """
    Senior Developer
    JavaScript, SQ, UK
    React Native, US
    """
    
    location = extract_location(text)
    print(f"Input Text: {text.strip()}")
    print(f"Extracted Location: {location}")
    
    if location["city"] in ["JavaScript", "SQ", "React Native"]:
        print("FAIL: Technical term extracted as City")
    elif location["state"] in ["SQ"]:
         print("FAIL: SQ extracted as state")
    else:
        print("PASS: Technical terms ignored")

def test_experience_header_ignoring():
    print("\n--- Testing Experience Header Ignoring ---")
    # Simulate text passed to extractor (already cleaned partially, but testing safety net)
    text = """
    Resume Details – Page 1 1
    Senior Software Engineer – Tech Solutions
    Jan 2020 - Present
    """
    
    result = extract_experience(text)
    work = result.get("work_history", [])
    if not work:
        print("FAIL: No job parsed")
        return

    job = work[0]
    print(f"Parsed Job: {job['job_title']} at {job['company']}")
    
    if "Resume Details" in job['job_title']:
        print("FAIL: Header captured in job title")
    else:
        print("PASS: header ignored")

def test_education_dedupe():
    print("\n--- Testing Education Deduplication ---")
    from services.extractors.education_extractor import extract_education
    text = """
    Bachelor of Technology in Computer Science
    JNTU University 2018
    Bachelor of Technology in Computer Science
    JNTU University 2018
    Master of Science
    """
    
    degrees = extract_education(text)
    print(f"Extracted: {len(degrees)} degrees")
    if len(degrees) == 2:
        print("PASS: Duplicates removed")
    else:
        print(f"FAIL: Expected 2, got {len(degrees)}")

def test_page_number_cleaning():
    print("\n--- Testing Page Number Cleaning ---")
    dirty_text = """
    1 Senior Software Engineer
    Page 2 Senior Developer
    """
    
    cleaned = clean_text(dirty_text)
    print(f"Original:\n{dirty_text}")
    print(f"Cleaned:\n{cleaned}")
    
    if "1 Senior" in cleaned or "Page 2" in cleaned:
        print("FAIL: Stray numbers or Page X pattern not removed")
    else:
        print("PASS: Artifacts removed")

def test_location_blacklist_round2():
    print("\n--- Testing Location Blacklist Round 2 ---")
    text = "Unit Testing, UK"
    location = extract_location(text)
    print(f"Input: {text}")
    print(f"Result: {location}")
    
    if location["city"] == "Unit Testing":
        print("FAIL: Unit Testing detected as city")
    else:
        print("PASS: Unit Testing ignored")

def test_gpe_filtering_blacklist():
    print("\n--- Testing GPE Filtering Blacklist ---")
    # "React" is a GPE for spaCy sometimes.
    text = "Location: Telukutla, React, UK"
    location = extract_location(text)
    print(f"Input: {text}")
    print(f"Result: {location}")
    
    if location["city"] == "React":
        print("FAIL: React detected as city via GPE fallback")
    elif location["state"] == "React":
        print("FAIL: React detected as state")
    else:
        print("PASS: React ignored in GPE list")

def test_nodejs_filtering():
    print("\n--- Testing Node.js Filtering ---")
    text = "Location: Telukutla, Node.js, UK"
    location = extract_location(text)
    print(f"Input: {text}")
    print(f"Result: {location}")
    
    if location["city"] == "Node.js":
        print("FAIL: Node.js detected as city")
    else:
        print("PASS: Node.js ignored")

def test_skill_extraction_json():
    print("\n--- Testing JSON-based Skill Extraction ---")
    from services.extractors.skills_extractor import extract_skills
    text = "Experienced in Python, Docker, Next.js, and Terraform."
    skills = extract_skills(text)
    
    names = [s["name"] for s in skills]
    print(f"Extracted Skills: {names}")
    
    expected = ["Python", "Docker", "Next.js", "Terraform"]
    missing = [e for e in expected if e not in names]
    
    if missing:
        print(f"FAIL: Missing skills: {missing}")
    else:
        print("PASS: All skills extracted from JSON DB")

if __name__ == "__main__":
    test_header_cleaning()
    test_location_blacklist()
    test_experience_header_ignoring()
    test_education_dedupe()
    test_page_number_cleaning()
    test_location_blacklist_round2()
    test_gpe_filtering_blacklist()
    test_nodejs_filtering()
    test_skill_extraction_json()
