import re
from typing import Optional

def extract_email(text: str) -> Optional[str]:
    """
    Extracts the first valid email address from the text.
    Prioritizes personal emails over generic ones.
    """
    # Regex pattern for email
    email_pattern = r'[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}'
    
    matches = re.findall(email_pattern, text, re.IGNORECASE)
    
    if not matches:
        return None
        
    unique_emails = list(set(matches))
    
    # Filter out common generic emails
    generic_prefixes = {'info', 'contact', 'support', 'admin', 'hr', 'jobs', 'careers', 'no-reply', 'noreply'}
    
    valid_emails = []
    for email in unique_emails:
        prefix = email.split('@')[0].lower()
        if prefix not in generic_prefixes:
            valid_emails.append(email)
            
    if not valid_emails:
        return unique_emails[0] # Fallback to first found
        
    return valid_emails[0] # Return the first valid one (often top of resume)
