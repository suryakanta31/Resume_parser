import unittest
from services.extractors.phone_extractor import extract_phone
from services.extractors.name_extractor import extract_name
from services.parsing.merge_engine import MergeEngine

class TestFixes(unittest.TestCase):
    
    def test_phone_extractor(self):
        # Test new robust patterns
        text = "Contact: 9876 543 210"
        # Expect E164 format (+91 for India as it likely fell back to IN or was detected as such)
        # Note: 9876... is a valid Indian mobile series.
        self.assertEqual(extract_phone(text), "+919876543210")
        
        text2 = "Mobile: +91 98765 43210"
        self.assertTrue("98765 43210" in extract_phone(text2) or "+91" in extract_phone(text2))
        
        # Test null case logic (should return something if valid pattern exists)
        text3 = "No phone here"
        self.assertIsNone(extract_phone(text3))

    def test_name_extractor_exclusion(self):
        # Scenario: Title on first line
        text = "Senior Full Stack Engineer\nJohn Doe"
        # Should NOT pick "Senior Full Stack Engineer"
        # Should ideally pick "John Doe" or return None if "John Doe" doesn't look like name
        # (Our mock text is short, heuristic might fail to find John Doe if not formatted right, but MAIN TEST is exclusion)
        
        # We need to mock spacy or just rely on the heuristic logic in the function.
        # Since I can't easily mock spacy in this environment without complex setup, 
        # I rely on the heuristic part of extract_name first.
        
        # Heuristic checks first few lines.
        name = extract_name("Senior Full Stack Engineer\n\nJohn Doe") 
        self.assertNotEqual(name, "Senior Full Stack Engineer")
        
    def test_merge_engine_sanity(self):
        # Bad data from user example
        bad_parsed = {
            "personal_info": {
                "full_name": "Senior Full Stack Engineer", # Should be rejected
                "phone": None,
                "email": "valid@email.com"
            },
            "work_history": [
                {"job_title": "Dev", "company": "A", "start_date": "2020", "duration_months": 12},
                {"job_title": "Dev", "company": "A", "start_date": "2020", "duration_months": 12} # Duplicate
            ]
        }
        
        existing_data = {
            "personal_info": {
                "full_name": "Real Name",
                "phone": "555-1234"
            }
        }
        
        merged = MergeEngine.merge(existing_data, bad_parsed)
        
        # 1. Check Name Preservation
        # The bad name "Senior..." should be rejected, so "Real Name" should be kept
        self.assertEqual(merged["personal_info"]["full_name"], "Real Name")
        
        # 2. Check Phone Preservation
        # New phone is None, old is present -> Keep old
        self.assertEqual(merged["personal_info"]["phone"], "555-1234")
        
        # 3. Check Deduplication
        # Work history has duplicate keys -> Should result in 1 entry
        self.assertEqual(len(merged["work_history"]), 1)

if __name__ == '__main__':
    unittest.main()
