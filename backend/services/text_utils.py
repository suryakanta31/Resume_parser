import re

class TextUtils:
    @staticmethod
    def clean_markdown(text: str) -> str:
        """
        Removes markdown artifacts:
        - Bold (**text**)
        - Headers (### text)
        - List markers (*, -) at start
        - Horizontal rules (---)
        """
        if not text:
            return ""
            
        # 1. Remove Markdown Bold/Italic wrappers (* or _)
        # Replace **word** with word
        clean = re.sub(r'\*\*(.*?)\*\*', r'\1', text)
        clean = re.sub(r'\*(.*?)\*', r'\1', clean)
        
        # 2. Remove Heading markers (### )
        clean = re.sub(r'^#+\s*', '', clean)
        
        # 3. Remove Horizontal Rules
        clean = re.sub(r'^\s*[-=_]{3,}\s*$', '', clean)
        
        return clean.strip()

    @staticmethod
    def clean_label(text: str, labels: list) -> str:
        """
        Removes prefixes like 'Name:', 'Phone:', etc.
        """
        if not text:
            return ""
            
        clean = text
        for label in labels:
            # Case insensitive remove at start
            pattern = r'^\s*' + re.escape(label) + r'\s*[:\-]\s*'
            clean = re.sub(pattern, '', clean, flags=re.IGNORECASE)
            
        return clean.strip()
    
    @staticmethod
    def clean_job_title(text: str) -> str:
        """
        Specific cleaner for Job Titles which might have leakage.
        Removes:
        - Leading bullets/dashes
        - Trailing garbage
        - Markdown
        """
        # First basic markdown clean
        clean = TextUtils.clean_markdown(text)
        
        # Remove leading list characters
        clean = re.sub(r'^[\s•●\-\*]+', '', clean)
        
        # Remove weird "---" noise if embedded
        clean = clean.replace("---", "")
        
        return clean.strip()
