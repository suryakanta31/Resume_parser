import re
from typing import Dict, Optional

def extract_urls(text: str) -> Dict[str, Optional[str]]:
    """
    Extracts and categorizes URLs (LinkedIn, GitHub, Portfolio).
    """
    urls = {
        "linkedin": None,
        "github": None,
        "portfolio": None
    }
    
    # Regex to capture URLs
    url_pattern = r'(https?://(?:www\.|(?!www))[a-zA-Z0-9][a-zA-Z0-9-]+[a-zA-Z0-9]\.[^\s]{2,}|www\.[a-zA-Z0-9][a-zA-Z0-9-]+[a-zA-Z0-9]\.[^\s]{2,}|[a-zA-Z0-9]+\.[a-zA-Z0-9]+\.[^\s]{2,})'
    
    found_urls = re.findall(url_pattern, text)
    
    for url in found_urls:
        url_lower = url.lower()
        if "linkedin.com" in url_lower:
            urls["linkedin"] = url
        elif "github.com" in url_lower:
            urls["github"] = url
        elif any(x in url_lower for x in [".com", ".net", ".io", ".me", ".dev"]) and not "@" in url_lower:
             # Very naive portfolio detection - assumes if not LI/GH and looks like a URL, might be portfolio
             # Prioritize personal domains
             if not urls["portfolio"]:
                urls["portfolio"] = url
                
    return urls
