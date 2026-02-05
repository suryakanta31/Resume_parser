import re
from typing import List, Dict
import spacy
import dateparser
from datetime import datetime
from dateutil.relativedelta import relativedelta
from dateutil import parser as dparser
from services.text_utils import TextUtils

# Load spaCy model
try:
    nlp = spacy.load("en_core_web_sm")
except:
    nlp = None

def extract_experience(text: str) -> Dict:
    """
    Parses the Experience section text into structured job blocks with accurate duration calculation.
    Follows strict rules for Page headers, 'Employment Period:', and deduplication.
    """
    
    # 1. Clean and normalize text
    # Remove "PROFESSIONAL EXPERIENCE – PAGE X" lines but treat them as section continuations
    # actually, we just ignore them as they break flow, unless they are the *only* thing on the line
    lines = text.split('\n')
    cleaned_lines = []
    
    for line in lines:
        stripped = line.strip()
        # Rule 1: Treat every block following this as work experience (already passed in `text` arg usually)
        # But we should ignore the header line itself to avoid it being captured as a job title
        if re.search(r'PROFESSIONAL EXPERIENCE.*PAGE \d+', stripped, re.IGNORECASE) or re.search(r'Resume Details', stripped, re.IGNORECASE):
            continue
        cleaned_lines.append(stripped) # Keep empty lines for now to detect paragraph breaks if needed
    
    jobs = []
    current_job = {}
    
    # Regex Patterns
    # Month: Jan, January, 01, 1
    month_regex = r'(?:Jan(?:uary)?|Feb(?:ruary)?|Mar(?:ch)?|Apr(?:il)?|May|Jun(?:e)?|Jul(?:y)?|Aug(?:ust)?|Sep(?:tember)?|Oct(?:ober)?|Nov(?:ember)?|Dec(?:ember)?|\d{1,2})'
    
    # Year: 1990 - 2099 (Strict to avoid phone numbers like 6371)
    year_only = r'\b(?:19|20)\d{2}\b'
    
    # ISO Date: YYYY-MM-DD (Restrict validation to 19xx-20xx)
    iso_date = r'\b(?:19|20)\d{2}-\d{2}-\d{2}\b'
    
    # Flexible Separator: Slash, Dot, Dash (with optional spaces) OR just whitespace
    # Matches: "01/2020", "01 / 2020", "01-2020", "01 - 2020", "Jan 2020"
    sep = r'(?:\s*[/\-\.]\s*|\s+)'

    # Groups
    start_group = f'(?P<start>{month_regex}{sep}{year_only}|{iso_date}|{year_only})'
    end_group = f'(?P<end>present|now|current|{month_regex}{sep}{year_only}|{iso_date}|{year_only})'
    
    # Combined: Start + separator + End
    # Support "Employment Period:" prefix, "From" prefix
    # Support en-dash, em-dash, etc.
    # Relaxed pattern: Allow spaces around separator, allow optional separator if context implies it
    date_pattern = re.compile(f'(?:Employment Period:?|Date:?|From|Start|Time)?\\s*:?\\s*{start_group}\\s?(?:-|–|—|to|until)?\\s?{end_group}', re.IGNORECASE)

    prev_line = ""
    
    # DEBUG: Print analyzed lines (limited) to help user debug
    # print(f"DEBUG Experience Extractor: Processing {len(cleaned_lines)} lines..")
    
    for i, line in enumerate(cleaned_lines):

        # Clean line to remove markdown noise for better matching
        # But keep a raw version if needed? No, usually cleaning helps matching too.
        line = TextUtils.clean_markdown(line)
        cleaned_lines[i] = line # Update the list? No, unsafe while iterating. just use local var.

        if not line:
            if current_job and not current_job.get("description_ended"):
                 # maybe paragraph break? for now, just append empty string or ignore
                 pass
            continue
            
        # Check for date line
        date_match = date_pattern.search(line)
        
        if date_match and len(line) < 120: # Found a potential header line or date line
            
            # Logic: If we found a date, this marks the start of a valid job entry context, 
            # BUT the Title/Company might have been on the previous line(s).
            
            if current_job:
                 jobs.append(current_job)
                 current_job = {}

            # Start new job
            current_job = {
                "start_raw": date_match.group("start"),
                "end_raw": date_match.group("end"),
                "responsibilities": [],
                "raw_header": line
            }
            
            # Rule 2 & 3: Employment dates may be on separate line.
            # If so, the Company/Title is likely in the previous 1-2 lines.
            
            # CRITICAL FIX: If the line has text *other* than the date, check it for title/company
            line_without_date = date_pattern.sub('', line).strip()
            
            header_candidates = []
            
            if len(line_without_date) > 5:
                # The line itself contains the title/company (e.g., "Software Engineer, Google Jan 2020 - Present")
                header_candidates.append(line)
            
            # Also check previous lines if the current line doesn't seem to have enough info or just to be safe
            if prev_line:
                # Validate candidate: Must be reasonably short and not look like a sentence
                clean_prev = TextUtils.clean_markdown(prev_line)
                if len(clean_prev) < 80 and not clean_prev.strip().endswith('.') and "responsible" not in clean_prev.lower():
                     header_candidates.insert(0, prev_line)
                
                # Check line before that too?
                if i > 1 and cleaned_lines[i-2]:
                    clean_prev_2 = TextUtils.clean_markdown(cleaned_lines[i-2])
                    if len(clean_prev_2) < 80 and not clean_prev_2.strip().endswith('.'):
                        header_candidates.insert(0, cleaned_lines[i-2])

            current_job["header_candidates"] = header_candidates
            
        else:
            if current_job:
                # Rule 5: All lines following...
                # Filter out obvious junk?
                current_job["responsibilities"].append(line)
            else:
                # Buffer lines that might be headers for the next job
                pass

        if line.strip():
             prev_line = line
        
    if current_job:
        jobs.append(current_job)

    # Process and Deduplicate
    processed_jobs = []
    seen_jobs = set() # (title, company, start, end)
    
    total_months = 0
    
    for job in jobs:
        # Determine Title and Company from "header_candidates" or "raw_header"
        raw_header = job["raw_header"]
        candidates = job.get("header_candidates", [])
        
        # Default extraction
        job_title = "Unknown Title"
        company = "Unknown Company"
        
        # Strategy: Use NLP on candidates combined
        full_header_text = " ".join(candidates) if candidates else raw_header
        
        if nlp:
            doc = nlp(full_header_text)
            orgs = [ent.text for ent in doc.ents if ent.label_ == "ORG"]
            if orgs:
                company = orgs[0]
                # Remove company from text to guess title?
                remaining = full_header_text.replace(company, "").strip(" -–,")
                if remaining and len(remaining) > 3:
                     job_title = remaining
            else:
                 # Fallback: Assume first part is Title, second is Company if separator exists
             # Try to split by common separators if we haven't found a separate company line
             # Separators: " - ", " – ", " at ", " | ", ","
             splitters = [" – ", " - ", " | ", " at ", ","]
             for splitter in splitters:
                 if splitter in full_header_text:
                     parts = full_header_text.split(splitter, 1)
                     job_title = parts[0].strip()
                     company = parts[1].strip()
                     # Cleanup date from company if somehow attached
                     # e.g. "Flipkart (2020-Present)"
                     if "(" in company and ")" in company:
                         # Remove date part from company name
                         company = re.sub(r'\s*\(.*?\)', '', company).strip()
                     break
             else:
                  # Note: This 'else' belongs to the for-loop (executed if no break)
                  pass
                  # Just guess the whole thing is the title if no ORG detected
                  # SAFEGUARD: If title is too long (> 50 chars) and has no clear structure, it's likely a description line
                  if len(full_header_text) > 50:
                      job_title = "Unknown Title"
                      # We can try to extract from the first few words if it looks like a title?
                      # For now, safer to say Unknown than to put a whole paragraph
                  else:
                     job_title = full_header_text
        else:
             if len(full_header_text) > 50:
                 job_title = "Unknown Title"
             else:
                 job_title = full_header_text

        # 2. Date Parsing
        start_date = None
        try:
            start_date = dparser.parse(job["start_raw"], fuzzy=True)
        except:
             # Fallback to slower NLP parser if strict parse fails
             start_date = dateparser.parse(job["start_raw"])
        
        end_raw_lower = job["end_raw"].lower()
        if "present" in end_raw_lower or "current" in end_raw_lower or "now" in end_raw_lower:
            end_date = datetime.now()
            is_current = True
            end_date_str = "Present"
        else:
            try:
                end_date = dparser.parse(job["end_raw"], fuzzy=True)
            except:
                end_date = dateparser.parse(job["end_raw"])
            is_current = False
            end_date_str = end_date.strftime("%b %Y") if end_date else job["end_raw"]
            
        start_date_str = start_date.strftime("%b %Y") if start_date else job["start_raw"]

        # Calculate Duration
        duration_months = 0
        if start_date and end_date:
            diff = relativedelta(end_date, start_date)
            duration_months = diff.years * 12 + diff.months
        
        # Rule 4: Deduplicate
        job_signature = (job_title.lower(), company.lower(), start_date_str, end_date_str)
        if job_signature in seen_jobs:
            continue
        seen_jobs.add(job_signature)
        
        processed_jobs.append({
            "job_title": job_title.strip(),
            "company": company.strip(),
            "location": "", # Not easily extracted from header without NER training on locations
            "start_date": start_date_str,
            "end_date": end_date_str,
            "duration_months": duration_months,
            "is_current": is_current,
            "responsibilities": job["responsibilities"] # List of strings
        })
        
        total_months += duration_months

    total_years = round(total_months / 12, 1)
    
    current_job_title = None
    current_company = None
    
    # Rule 7: Most recent job (Present) is current
    # Find first job with "Present" or just the first one?
    # Usually resumes are reverse chronological.
    for job in processed_jobs:
        if job["end_date"] == "Present":
            current_job_title = job["job_title"]
            current_company = job["company"]
            break
            
    if not current_job_title and processed_jobs:
         current_job_title = processed_jobs[0]["job_title"]
         current_company = processed_jobs[0]["company"]

    return {
        "work_history": processed_jobs,
        "total_experience_years": total_years,
        "current_job_title": current_job_title,
        "current_company": current_company
    }
