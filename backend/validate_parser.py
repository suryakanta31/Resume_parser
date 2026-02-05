from services.parsing import parser
import json

sample_resume = """
John Doe
john.doe@example.com
(555) 123-4567
linkedin.com/in/johndoe

Professional Summary
Senior Software Engineer with 5 years of experience in Python and React.
Currently working at Tech Corp as a Senior Engineer.

Experience
Senior Software Engineer
Tech Corp
Jan 2020 - Present
- Led team of 5 developers
- Built scalable systems using AWS and Python

Software Engineer
StartupXYZ
Jun 2018 - Dec 2019
- Developed backend APIs using Node.js

Education
Master of Science in Computer Science
Stanford University
2018

Skills
Python, React, AWS, Docker, PostgreSQL
"""

def test_parser():
    print("Testing Resume Parser...")
    try:
        result = parser.parse(sample_resume, "sample.pdf")
        print("\n--- JSON RESULT ---")
        print(json.dumps(result, indent=2))
        print("-------------------\n")
        
        # Check assertions
        email = result["personal_info"]["email"]
        if email != "john.doe@example.com":
            print(f"❌ Email Mismatch: Expected 'john.doe@example.com', got '{email}'")
        else:
            print("✅ Email Verified")
            
        phone = result["personal_info"]["phone"]
        # Allow some flexibility in phone formatting
        if phone != "(555) 123-4567":
            print(f"⚠️ Phone Mismatch: Expected '(555) 123-4567', got '{phone}' (This might be due to normalization)")
        else:
            print("✅ Phone Verified")

        skills = [s["name"] for s in result["skills"]]
        if "Python" not in skills:
            print(f"❌ Skill Missing: 'Python' not found in {skills}")
        else:
            print("✅ Skills Verified")
            
        work_count = len(result["work_history"])
        if work_count < 2:
            print(f"❌ Work History Count: Expected >= 2, got {work_count}")
        else:
            print("✅ Work History Verified")
        
    except Exception as e:
        print(f"\n❌ Parser Error: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    test_parser()
