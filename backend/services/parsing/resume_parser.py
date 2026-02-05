from typing import Dict, Any
from services.section_detector import detect_sections
from services.extractors import (
    extract_email, extract_phone, extract_name, extract_urls,
    extract_skills, extract_experience, extract_education, extract_location
)
from services.extractors.project_extractor import extract_projects
from services.language_detector import detect_language
import statistics
from services.parsing.scoring_engine import ScoringEngine
from services.text_utils import TextUtils

import time

class ResumeParser:
    def __init__(self):
        pass

    def parse(self, text: str, file_path: str = "", page_count: int = 0) -> Dict[str, Any]:
        """
        Orchestrates the parsing process.
        """
        start_time = time.time()
        
        # 1. Detect Sections
        sections = detect_sections(text)
        
        # 2. Extract Global Info (Personal, Skills, URL)
        personal_info = {
            "full_name": extract_name(text),
            "email": extract_email(text),
            "phone": extract_phone(text),
            "location": extract_location(text),
            "urls": extract_urls(text),
            "confidence": 0.0 # To be calculated
        }
        
        # 3. Extract Section-Specific Info
        experience_text = sections.get("experience", "") + "\n" + sections.get("work_experience", "")
        extracted_experience = extract_experience(experience_text)
        
        # Fallback: If no work history found, scan 'uncategorized' (often parser misses headers)
        if not extracted_experience.get("work_history"):
            print("Fallback: Scanning uncategorized text for work experience...")
            fallback_experience = extract_experience(sections.get("uncategorized", ""))
            if fallback_experience.get("work_history"):
                extracted_experience = fallback_experience
        
        education_text = sections.get("education", "")
        extracted_education = extract_education(education_text)
        
        # 4. Extract Skills (Global + Section focused if needed, currently global)
        skills = extract_skills(text)

        # 5. Extract Projects
        projects_text = sections.get("projects", "")
        extracted_projects = extract_projects(projects_text)
        
        # 6. Validation & Confidence Scoring
        confidence = self._calculate_confidence(personal_info, extracted_experience, extracted_education, skills)
        personal_info["confidence"] = confidence["personal"]
        
        processing_time_ms = int((time.time() - start_time) * 1000)
        
        # 6. Construct Final JSON
        parsed_data = {
            "personal_info": personal_info,
            "professional_info": {
                "total_experience_years": extracted_experience.get("total_experience_years", 0),
                "current_job_title": TextUtils.clean_job_title(extracted_experience.get("current_job_title", "")),
                "current_company": TextUtils.clean_markdown(extracted_experience.get("current_company", "")),
                "confidence": confidence["professional"]
            },
            "skills": skills,
            "projects": extracted_projects,
            "work_history": extracted_experience.get("work_history", []),
            "education": extracted_education,
            "metadata": {
                "overall_confidence": confidence["overall"],
                "language": detect_language(text),
                "file_type": file_path.split('.')[-1] if file_path else "unknown",
                "page_count": page_count,
                "parsing_time_ms": processing_time_ms,
                "_debug": {
                    "detected_sections": list(sections.keys()),
                    "section_lengths": {k: len(v) for k, v in sections.items()}
                }
            }
        }
        
        # 7. AI Confidence Scoring
        confidence_analysis = ScoringEngine.calculate_score(parsed_data)
        parsed_data["confidence_analysis"] = confidence_analysis
        
        return parsed_data

    def _calculate_confidence(self, personal, experience, education, skills) -> Dict[str, float]:
        """
        Calculates confidence scores using Weighted Average as per architecture:
        (Email*0.15 + Phone*0.15 + Name*0.10 + Skills*0.20 + Experience*0.25 + Education*0.15)
        
        Base Confidence Targets (if found):
        - Email: 0.98 (Regex)
        - Phone: 0.95 (Validation)
        - Name: 0.92 (Heuristic/NER)
        - Skills: 0.85 (DB Match)
        - Experience: 0.88 (NER + Patterns)
        - Education: 0.87 (Keyword)
        """
        score = 0.0
        
        # 1. Email (15%) - Target 0.98
        email_score = 0.98 if personal.get("email") else 0.0
        score += email_score * 0.15
        
        # 2. Phone (15%) - Target 0.95
        phone_score = 0.95 if personal.get("phone") else 0.0
        score += phone_score * 0.15
        
        # 3. Name (10%) - Target 0.92
        name_score = 0.92 if personal.get("full_name") else 0.0
        score += name_score * 0.10
        
        # 4. Skills (20%) - Target 0.85
        # Require at least some skills for full score, else partial
        skill_count = len(skills)
        if skill_count >= 5:
            skill_score = 0.85
        elif skill_count > 0:
            skill_score = 0.60 # Partial confidence if very few skills
        else:
            skill_score = 0.0
        score += skill_score * 0.20
        
        # 5. Experience (25%) - Target 0.88
        # Check if actual jobs were parsed
        jobs = experience.get("work_history", [])
        if len(jobs) > 0:
            # Quality check: do we have titles and dates?
            valid_jobs = sum(1 for job in jobs if job.get("job_title") and job.get("start_date"))
            quality_ratio = valid_jobs / len(jobs)
            exp_score = 0.88 * quality_ratio
        else:
            exp_score = 0.0
        score += exp_score * 0.25
        
        # 6. Education (15%) - Target 0.87
        edu_score = 0.87 if education else 0.0
        score += edu_score * 0.15
        
        return {
            "personal": (email_score + phone_score + name_score) / 3, # Approximate for sub-section
            "professional": exp_score,
            "overall": round(score, 2)
        }

parser = ResumeParser()
