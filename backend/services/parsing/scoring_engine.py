import re
from typing import Dict, Any, List

class ScoringEngine:
    @staticmethod
    def calculate_score(data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Calculates the Resume Confidence Percentage based on 6 criteria.
        Returns a STRICT JSON structure as required.
        """
        score = 0.0
        factors = []
        
        # Extract data for easier access
        personal = data.get("personal_info", {})
        skills = data.get("skills", [])
        # Handle cases where skills might be a list of strings or list of objects
        if skills and isinstance(skills[0], dict):
             flat_skills = [s.get("name", "") for s in skills]
        else:
             flat_skills = skills
             
        experience = data.get("work_history", [])
        if not experience: # Try professional_info fallback if structure differs
             experience = data.get("professional_info", {}).get("work_history", [])
             
        projects = data.get("projects", [])
        education = data.get("education", [])
        sections = data.get("metadata", {}).get("_debug", {}).get("detected_sections", [])

        # 1. Resume Completeness (20%)
        # Name, Contact, Skills, Experience
        completeness_score = 0
        if personal.get("full_name"): completeness_score += 5
        if personal.get("email") or personal.get("phone"): completeness_score += 5
        if flat_skills: completeness_score += 5
        if experience: completeness_score += 5
        
        score += completeness_score
        if completeness_score == 20:
            factors.append("Resume is complete with all key sections.")
        else:
            factors.append("Missing some key sections (Name, Contact, Skills, or Experience).")

        # 2. Skills Clarity & Relevance (30%)
        # Quantity and quality of skills
        skills_score = 0
        skill_count = len(flat_skills)
        if skill_count >= 10:
            skills_score = 30
            factors.append("Strong technical skillset detected.")
        elif skill_count >= 5:
            skills_score = 20
            factors.append("Moderate skill representation.")
        elif skill_count > 0:
            skills_score = 10
            factors.append("Few skills detected.")
        else:
            factors.append("No explicit skills section found.")
        score += skills_score

        # 3. Experience Clarity (20%)
        # Job titles, duration, descriptions
        exp_score = 0
        if experience:
            valid_jobs = 0
            has_descriptions = False
            for job in experience:
                # Check for title and company (basic validity)
                if job.get("job_title") and job.get("company"):
                    valid_jobs += 1
                # Check for description length
                if job.get("description") and len(job.get("description")) > 20:
                    has_descriptions = True
            
            if valid_jobs > 0:
                exp_score += 10 # Base for having valid structure
                if has_descriptions:
                    exp_score += 10 # Bonus for detailed descriptions
                    factors.append("Detailed work experience with descriptions.")
                else:
                    factors.append("Work experience listed but lacks detailed descriptions.")
        else:
            factors.append("No work experience detected.")
            
        score += exp_score

        # 4. Projects/Internships/Evidence (15%)
        # Projects or GitHub/Portfolio URLs
        evidence_score = 0
        has_projects = len(projects) > 0
        has_urls = len(personal.get("urls", [])) > 0
        
        if has_projects:
            evidence_score += 10
        if has_urls:
            evidence_score += 5
            
        score += evidence_score
        if has_projects or has_urls:
            factors.append("Evidence of practical work found (Projects or URLs).")

        # 5. Structure & Formatting Quality (10%)
        # Inferred from distinct section detection
        structure_score = 0
        # Common standard sections
        std_sections = {"experience", "education", "skills", "projects", "summary"}
        detected_std = set(sections) & std_sections
        if len(detected_std) >= 3:
            structure_score = 10
            factors.append("Well-structured document with clear standard sections.")
        elif len(detected_std) >= 1:
            structure_score = 5
        else:
            factors.append("Structure is unclear or non-standard.")
            
        score += structure_score

        # 6. Consistency/Low Ambiguity (5%)
        # Penalty-based: check for overlapping dates or missing dates (simplified)
        consistency_score = 5
        if experience:
             # If we have jobs but no start dates, penalize
             params_missing = sum(1 for j in experience if not j.get("start_date"))
             if params_missing > 0:
                 consistency_score = 0
                 factors.append("Some ambiguity in job timelines.")
        score += consistency_score

        # Normalize and Finalize
        final_score = int(min(max(score, 0), 100))
        
        # Determine Level
        if final_score >= 80:
            level = "High"
            summary = "Excellent resume with comprehensive details and clear structure."
        elif final_score >= 50:
            level = "Medium"
            summary = "Good resume but could be more detailed or better structured."
        else:
            level = "Low"
            summary = "Resume lacks sufficient detail or key sections are missing."

        return {
            "resume_confidence_percentage": final_score,
            "confidence_level": level,
            "confidence_summary": summary,
            "confidence_factors": factors[:3] # Limit to top 3 factors
        }
