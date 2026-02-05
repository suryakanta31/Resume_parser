import re
import phonenumbers
from typing import Optional

def extract_phone(text: str) -> Optional[str]:
    """
    Extracts phone number using regex and validates with phonenumbers lib.
    """
    # Common phone patterns
    patterns = [
        r'\+?\d{1,3}[-.\s]?\(?\d{3}\)?[-.\s]?\d{3}[-.\s]?\d{4}', # +1 (555) 123-4567
        r'\b\d{3}[-.\s]?\d{3}[-.\s]?\d{4}\b', # 555-123-4567
        r'\+\d{10,15}', # International no delimiters
        r'\b\d{5}\s?\d{5}\b', # Common Indian format 98765 43210
        r'\b\d{4}\s?\d{3}\s?\d{3}\b', # 9876 543 210
        r'Mobile\s*[:.-]\s*[\d+\s-]+', # "Mobile: +91 ..." labeled
        r'Phone\s*[:.-]\s*[\d+\s-]+' # "Phone: ..." labeled
    ]
    
    potential_numbers = []
    
    for pattern in patterns:
        matches = re.findall(pattern, text)
        potential_numbers.extend(matches)
        
    if not potential_numbers:
        return None
        
    # Validate
    for num in potential_numbers:
        try:
            # Assume US/IN if no country code, but let's try to parse liberally
            # This logic can be improved by trying to parse with 'US' or 'IN' as default
            parsed = phonenumbers.parse(num, "US") 
            if phonenumbers.is_valid_number(parsed):
                return phonenumbers.format_number(parsed, phonenumbers.PhoneNumberFormat.E164)
            
            # Try IN
            parsed_in = phonenumbers.parse(num, "IN")
            if phonenumbers.is_valid_number(parsed_in):
                return phonenumbers.format_number(parsed_in, phonenumbers.PhoneNumberFormat.E164)

        except:
            continue
            
    # Fallback: Return raw match if validation fails (sometimes lib is too strict)
    return potential_numbers[0]
