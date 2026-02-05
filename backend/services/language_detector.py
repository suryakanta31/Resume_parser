from langdetect import detect, DetectorFactory
from typing import Optional

# Ensure consistent results
DetectorFactory.seed = 0

def detect_language(text: str) -> str:
    """
    Detects the language of the given text.
    
    Args:
        text (str): The text to analyze.
        
    Returns:
        str: ISO 639-1 language code (e.g., 'en', 'fr') or 'unknown' if detection fails.
    """
    if not text or not text.strip():
        return "unknown"
        
    try:
        # Detect functionality
        # We might want to pass a larger chunk if the text is huge, but usually resume text is fine.
        lang = detect(text)
        return lang
    except Exception:
        return "unknown"
