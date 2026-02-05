from typing import Dict, Any, List
import re

class MergeEngine:
    @staticmethod
    def merge(existing: Dict[str, Any], new: Dict[str, Any]) -> Dict[str, Any]:
        """
        Merges new resume data into existing data following preservation rules:
        - Never overwrite non-null with null.
        - Prefer longer/more complete values.
        - Deduplicate lists (Experience, Skills, etc.).
        """
        if not existing:
            return new
            
        merged = existing.copy()
        
        # 1. Personal Info
        merged["personal_info"] = MergeEngine._merge_personal(
            existing.get("personal_info", {}), 
            new.get("personal_info", {})
        )
        
        # 2. Professional Info (Summary stats)
        # Usually re-calculated from merged lists, but let's merge for now
        merged["professional_info"] = MergeEngine._merge_professional(
            existing.get("professional_info", {}),
            new.get("professional_info", {})
        )
        
        # 3. Skills (Deduplicate by Name)
        merged["skills"] = MergeEngine._merge_skills(
            existing.get("skills", []),
            new.get("skills", [])
        )
        
        # 4. Work History (Smart Merge)
        merged["work_history"] = MergeEngine._merge_work_history(
            existing.get("work_history", []),
            new.get("work_history", [])
        )
        
        # 5. Education
        merged["education"] = MergeEngine._merge_education(
            existing.get("education", []),
            new.get("education", [])
        )
        
        # 6. Projects
        merged["projects"] = MergeEngine._merge_projects(
            existing.get("projects", []),
            new.get("projects", [])
        )
        
        # 7. Metadata (Prefer new parsing metadata usually, but keep old ID if any)
        # Actually metadata usually reflects the *latest* parse run.
        merged["metadata"] = new.get("metadata", existing.get("metadata", {}))
        
        return merged

    @staticmethod
    def _merge_personal(old: Dict, new: Dict) -> Dict:
        res = old.copy()
        
        # String fields: Name, Email, Phone
        for field in ["full_name", "email", "phone"]:
            old_val = old.get(field)
            new_val = new.get(field)
            if MergeEngine._is_better(old_val, new_val):
                res[field] = new_val
                
        # Location (Dict)
        old_loc = old.get("location", {})
        new_loc = new.get("location", {})
        res_loc = old_loc.copy()
        for k in ["city", "state", "country"]:
            if MergeEngine._is_better(old_loc.get(k), new_loc.get(k)):
                res_loc[k] = new_loc.get(k)
        res["location"] = res_loc
        
        # URLs (Dict or List?) - Assuming Dict based on user example
        # User example: "urls": {"linkedin": "...", "github": "..."}
        old_urls = old.get("urls", {})
        new_urls = new.get("urls", {})
        # If it's a list (legacy), convert? User example shows Dict. 
        # But extractor returns List usually. Let's handle both.
        if isinstance(old_urls, list): old_urls = {} # Convert/Drop legacy
        if isinstance(new_urls, list): new_urls = {} 
        
        res_urls = old_urls.copy()
        if isinstance(new_urls, dict):
            for k, v in new_urls.items():
                if v and v not in ["", None]:
                    res_urls[k] = v
        res["urls"] = res_urls
        
        # Sanity Check: Name
        if res.get("full_name"):
             if MergeEngine._is_job_title(res["full_name"]):
                 # Revert to old if valid, or clear?
                 # Rule: "Full name must be a PERSON NAME"
                 # If new is invalid, keep old.
                 res["full_name"] = old.get("full_name") # Rollback
        
        return res

    @staticmethod
    def _merge_professional(old: Dict, new: Dict) -> Dict:
        res = old.copy()
        # Prefer new confidence
        if new.get("confidence"):
            res["confidence"] = new["confidence"]
        # Recalculate experience years later? Or take max?
        old_exp = old.get("total_experience_years", 0) or 0
        new_exp = new.get("total_experience_years", 0) or 0
        res["total_experience_years"] = max(old_exp, new_exp)
        
        if new.get("current_job_title"): res["current_job_title"] = new["current_job_title"]
        if new.get("current_company"): res["current_company"] = new["current_company"]
        
        return res

    @staticmethod
    def _merge_skills(old: List, new: List) -> List:
        # Deduplicate by name (case-insensitive)
        seen = {}
        # Load old first
        for s in old:
            name = s.get("name", "").lower()
            if name: seen[name] = s
            
        # Merge new
        for s in new:
            name = s.get("name", "").lower()
            if name:
                if name in seen:
                    # Update if new has more info (e.g. proficiency)
                    if s.get("proficiency") and not seen[name].get("proficiency"):
                         seen[name]["proficiency"] = s["proficiency"]
                    # Sum counts?
                    # seen[name]["count"] += s.get("count", 0) 
                else:
                    seen[name] = s
                    
        return list(seen.values())

    @staticmethod
    def _merge_work_history(old: List, new: List) -> List:
        # Deduplicate by (Title + Company) similarity
        merged_jobs = list(old)
        
        for new_job in new:
            match_index = -1
            for i, old_job in enumerate(merged_jobs):
                # Check similarity
                if MergeEngine._jobs_match(old_job, new_job):
                    match_index = i
                    break
            
            if match_index >= 0:
                # Merge logic: prefer longer description, more precise dates
                existing = merged_jobs[match_index]
                
                # Description
                old_desc = existing.get("responsibilities", [])
                new_desc = new_job.get("responsibilities", [])
                # If new desc is longer/more detailed, replace. 
                # Or append unique? "Merge repeated roles" -> usually append unique bullets
                combined_desc = existing.get("responsibilities", [])
                # Add new bullets if not present
                for bullet in new_desc:
                    if bullet not in combined_desc:
                        combined_desc.append(bullet)
                existing["responsibilities"] = combined_desc
                
                # Dates: New parse might be better?
                if new_job.get("duration_months", 0) > existing.get("duration_months", 0):
                    existing["start_date"] = new_job["start_date"]
                    existing["end_date"] = new_job["end_date"]
                    existing["duration_months"] = new_job["duration_months"]
                
                merged_jobs[match_index] = existing
            else:
                merged_jobs.append(new_job)
                
        return merged_jobs

    @staticmethod
    def _merge_education(old: List, new: List) -> List:
        # Deduplicate by Degree + Institution
        seen = {}
        for edu in old:
            key = (edu.get("degree", "").lower(), edu.get("institution", "").lower())
            seen[key] = edu
            
        for edu in new:
            key = (edu.get("degree", "").lower(), edu.get("institution", "").lower())
            if key in seen:
                # Update if new has year and old doesn't
                if edu.get("year") and not seen[key].get("year"):
                    seen[key]["year"] = edu["year"]
            else:
                seen[key] = edu
        return list(seen.values())

    @staticmethod
    def _merge_projects(old: List, new: List) -> List:
        seen = {}
        for p in old:
            name = p.get("name", "").lower()
            seen[name] = p
        
        for p in new:
            name = p.get("name", "").lower()
            if name in seen:
                # Update description if better
                if len(p.get("description", "")) > len(seen[name].get("description", "")):
                    seen[name]["description"] = p["description"]
            else:
                seen[name] = p
        return list(seen.values())

    @staticmethod
    def _is_better(old_val, new_val) -> bool:
        """Returns True if new_val should replace old_val"""
        if not new_val:
            return False
        if not old_val:
            return True
        # If both exist, rule: prefer longer string?
        if isinstance(new_val, str) and isinstance(old_val, str):
            return len(new_val) > len(old_val)
        return True # Default overwrite if not strings

    @staticmethod
    def _jobs_match(j1: Dict, j2: Dict) -> bool:
        # Fuzzy match title and company
        t1 = j1.get("job_title", "").lower()
        c1 = j1.get("company", "").lower()
        t2 = j2.get("job_title", "").lower()
        c2 = j2.get("company", "").lower()
        
        # Exact match on normalized strings
        return t1 == t2 and c1 == c2

    @staticmethod
    def _is_job_title(text: str) -> bool:
        job_titles = ["engineer", "developer", "manager", "consultant", "analyst", "designer", "architect", "lead", "senior", "junior"]
        lower = text.lower()
        return any(t in lower for t in job_titles)
