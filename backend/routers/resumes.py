from fastapi import APIRouter, UploadFile, File, Depends, HTTPException
from sqlalchemy.orm import Session
from database import get_db
from services import upload, extraction, security
from services.parsing import parser
import models
import traceback
import json

router = APIRouter()

@router.get("/")
def get_all_candidates(db: Session = Depends(get_db)):
    candidates = db.query(models.Candidate).order_by(models.Candidate.created_at.desc()).all()
    return candidates

@router.get("/{candidate_id}")
def get_candidate_by_id(candidate_id: str, db: Session = Depends(get_db)):
    candidate = db.query(models.Candidate).filter(models.Candidate.id == candidate_id).first()
    if not candidate:
        raise HTTPException(status_code=404, detail="Candidate not found")
    
    # Ensure relations are loaded if needed, or rely on lazy loading (FastAPI defaults to ORM mode usually works if Pydantic skipped)
    # But here we are returning ORM objects directly? 
    # FastAPI will try to serialize. If we don't have Pydantic models defined as response_model, it might fail on circular refs if any.
    # The models show back_populates.
    # Let's return the candidate object. FastAPI handles basic ORM serialization if no circular loops cause recursion error.
    # Taking a safe bet: returning the dict or relying on standard encoding.
    return candidate


@router.post("/upload")
async def upload_resume(file: UploadFile = File(...), db: Session = Depends(get_db)):
    # 0. SECURITY VALIDATION
    await security.validate_file(file)

    # 1. CHECK DUPLICATES (Hash check or Filename check)
    existing = db.query(models.Candidate).filter(
        models.Candidate.original_filename == file.filename,
        models.Candidate.parsing_status != "failed" 
    ).first()
    
    import os

    if existing:
        # DEVELOPMENT MODE: If file exists, delete it and re-parse to allow testing logic changes.
        print(f"Duplicate found for {file.filename}. Deleting existing record to re-parse.")
        
        # Delete old file if exists (handling legacy records where file might still be there)
        if existing.resume_file_path and os.path.exists(existing.resume_file_path):
            try:
                os.remove(existing.resume_file_path)
            except Exception:
                pass
                
        db.delete(existing)
        db.commit()


    # 1. SAVE FILE TEMPORARILY
    file_path = None
    try:
        # Use save_to_temp instead of save_uploaded_file
        file_path = await upload.save_to_temp(file)
        
        # 2. CREATE DB RECORD (INITIAL "PENDING" STATE)
        # resume_file_path is None because we don't save it permanently
        candidate = models.Candidate(
            original_filename=file.filename,
            resume_file_path=None, 
            parsing_status="pending",
            parsed_data={}
        )
        db.add(candidate)
        db.commit()
        db.refresh(candidate)
    
        # 3. TEXT EXTRACTION & PROCESSING (OFFLOAD TO THREAD)
        try:
            from fastapi.concurrency import run_in_threadpool
            
            # Heavy CPU work wrapper
            def parse_sync_logic(f_path):
                # Extract
                txt, p_count = extraction.extract_text(f_path)
                if not txt.strip():
                     raise ValueError("No text extracted (scanned PDF or empty file)")
                # Parse
                return parser.parse(txt, f_path, p_count)
    
            # Run in threadpool
            parsed_result = await run_in_threadpool(parse_sync_logic, file_path)
            
            # 5. UPDATE CANDIDATE RECORD
            candidate.parsing_status = "success"
            candidate.parsed_data = parsed_result
            candidate.parsing_confidence = parsed_result["metadata"]["overall_confidence"]
            candidate.parsing_time_ms = parsed_result["metadata"]["parsing_time_ms"]
            
            # Save Resume Quality Score (0-100)
            if "confidence_analysis" in parsed_result:
                candidate.resume_quality_score = parsed_result["confidence_analysis"].get("resume_confidence_percentage")

            # Map Personal Info
            p_info = parsed_result["personal_info"]
            candidate.full_name = p_info.get("full_name")
            candidate.email = p_info.get("email")
            candidate.phone = p_info.get("phone")
            
            loc_info = p_info.get("location", {})
            candidate.location_city = loc_info.get("city")
            candidate.location_state = loc_info.get("state")
            candidate.location_country = loc_info.get("country")
            
            candidate.linkedin_url = p_info.get("urls", {}).get("linkedin")
            candidate.github_url = p_info.get("urls", {}).get("github")
            candidate.portfolio_url = p_info.get("urls", {}).get("portfolio")
            
            # Map Professional Info
            prof_info = parsed_result["professional_info"]
            candidate.total_experience_years = prof_info.get("total_experience_years")
            candidate.current_job_title = prof_info.get("current_job_title")
            candidate.current_company = prof_info.get("current_company")
            
            # 6. SAVE RELATED TABLES (WorkHistory, Education, Skills)
            
            # Work History
            for job in parsed_result["work_history"]:
                work_entry = models.WorkHistory(
                    candidate_id=candidate.id,
                    job_title=job.get("job_title"),
                    company=job.get("company"),
                    start_date=job.get("start_date"),
                    end_date=job.get("end_date"),
                    is_current=job.get("is_current"),
                    responsibilities=job.get("responsibilities")
                )
                db.add(work_entry)
                
            # Education
            for edu in parsed_result["education"]:
                edu_entry = models.Education(
                    candidate_id=candidate.id,
                    degree=edu.get("degree"),
                    institution=edu.get("institution"),
                    graduation_year=edu.get("year")
                )
                db.add(edu_entry)
                
            # Skills (Many-to-Many) - Optimized Batch Process
            if parsed_result["skills"]:
                skill_names = list(set([s["name"] for s in parsed_result["skills"]]))
                
                # 1. Fetch existing skills
                existing_skills = db.query(models.Skill).filter(models.Skill.name.in_(skill_names)).all()
                existing_skill_map = {s.name: s for s in existing_skills}
                
                # 2. Identify new skills
                new_skill_names = [name for name in skill_names if name not in existing_skill_map]
                
                # 3. Create new skills
                new_skill_objects = []
                for name in new_skill_names:
                    new_skill_objects.append(models.Skill(name=name, category="inferred"))
                
                if new_skill_objects:
                    db.add_all(new_skill_objects)
                    db.flush() # Get IDs
                    
                    # Update map with new objects
                    for s in new_skill_objects:
                        existing_skill_map[s.name] = s
                
                # 4. Create Links
                skill_links = []
                candidate_skill_map = {s["name"]: s for s in parsed_result["skills"]}
                
                for name in skill_names:
                    skill_obj = existing_skill_map.get(name)
                    skill_data = candidate_skill_map.get(name)
                    
                    if skill_obj:
                        skill_links.append(models.CandidateSkill(
                            candidate_id=candidate.id,
                            skill_id=skill_obj.id,
                            proficiency=skill_data.get("proficiency"),
                            mention_count=skill_data.get("count", 1)
                        ))
                
                if skill_links:
                    db.add_all(skill_links)
    
            db.commit()
    
        except Exception as e:
            print(f"Parsing failed for {file.filename}: {traceback.format_exc()}")
            candidate.parsing_status = "failed"
            db.commit()
            
            return {
                "candidate_id": candidate.id,
                "status": "failed",
                "error": "Failed to process document.",
            }
        
        return {
            "candidate_id": candidate.id,
            "status": "success",
            "data": parsed_result
        }
        
    except HTTPException as he:
        raise he
    except Exception as e:
        print(f"Upload/Processing error: {str(e)}")
        raise HTTPException(status_code=500, detail="Internal server error during file upload.")
    finally:
        # CLEANUP: Delete the temp file
        if file_path and os.path.exists(file_path):
            try:
                os.remove(file_path)
            except Exception as e:
                print(f"Warning: Failed to delete temp file {file_path}: {e}")

@router.put("/{candidate_id}")
def update_candidate(candidate_id: str, data: dict, db: Session = Depends(get_db)):
    candidate = db.query(models.Candidate).filter(models.Candidate.id == candidate_id).first()
    if not candidate:
        raise HTTPException(status_code=404, detail="Candidate not found")
        
    # Update core fields
    # Note: frontend sends specific structure, we map it back or just save the blob
    # For now, let's update specific fields if provided, and update the parsed_data blob
    
    if "data" in data:
         # Update the JSON blob
         candidate.parsed_data = data["data"]
         
         # Update columns to stay in sync
         p_info = data["data"].get("personal_info", {})
         prof_info = data["data"].get("professional_info", {})
         
         candidate.full_name = p_info.get("full_name")
         candidate.email = p_info.get("email")
         candidate.phone = p_info.get("phone")
         
         loc_info = p_info.get("location", {})
         candidate.location_city = loc_info.get("city")
         candidate.location_state = loc_info.get("state")
         candidate.location_country = loc_info.get("country")
         
         candidate.total_experience_years = prof_info.get("total_experience_years")
         candidate.current_job_title = prof_info.get("current_job_title")
         candidate.current_company = prof_info.get("current_company")
         
         # Note: deeply updating relations (skills, work history) is complex.
         # For this MVP, we might rely on the JSON blob for display if the frontend re-fetches it,
         # OR we should ideally rebuild relations.
         # Let's simple-update the JSON and main columns for now to support the "Save" button 
         # validating the JSON correction flow.
         
         # Force update flag if needed (in some SQLA versions)
         from sqlalchemy.orm.attributes import flag_modified
         flag_modified(candidate, "parsed_data")
         
    db.commit()
    return {"status": "success", "message": "Candidate updated successfully"}

@router.delete("/{candidate_id}")
def delete_candidate(candidate_id: str, db: Session = Depends(get_db)):
    """
    Deletes a candidate and their associated file.
    """
    candidate = db.query(models.Candidate).filter(models.Candidate.id == candidate_id).first()
    if not candidate:
        raise HTTPException(status_code=404, detail="Candidate not found")
        
    # Delete file from disk
    if candidate.resume_file_path:
        import os
        try:
            if os.path.exists(candidate.resume_file_path):
                os.remove(candidate.resume_file_path)
        except Exception as e:
            print(f"Error deleting file {candidate.resume_file_path}: {e}")
            # Continue to delete DB record anyway

    # Delete from DB (cascade should handle related tables)
    db.delete(candidate)
    db.commit()
    
    return {"status": "success", "message": "Candidate deleted successfully"}
