from sqlalchemy import Column, Integer, String, Float, DateTime, JSON, ForeignKey, Text, Boolean
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
import uuid
from database import Base

class Candidate(Base):
    __tablename__ = "candidates"

    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    original_filename = Column(String)
    resume_file_path = Column(String)
    parsing_status = Column(String, default="pending") # pending, success, failed
    parsing_confidence = Column(Float, nullable=True)
    parsing_time_ms = Column(Integer, nullable=True)
    parsed_data = Column(JSON, nullable=True) # Full JSON dump for backup/easy access
    resume_quality_score = Column(Integer, nullable=True) # 0-100 score from ScoringEngine
    
    # Extracted Personal Info
    full_name = Column(String, nullable=True)
    email = Column(String, nullable=True)
    phone = Column(String, nullable=True)
    location_city = Column(String, nullable=True)
    location_state = Column(String, nullable=True)
    location_country = Column(String, nullable=True)
    linkedin_url = Column(String, nullable=True)
    github_url = Column(String, nullable=True)
    portfolio_url = Column(String, nullable=True)
    
    # Professional Summary
    total_experience_years = Column(Float, nullable=True)
    current_job_title = Column(String, nullable=True)
    current_company = Column(String, nullable=True)
    
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    # Relationships
    work_history = relationship("WorkHistory", back_populates="candidate", cascade="all, delete-orphan")
    education = relationship("Education", back_populates="candidate", cascade="all, delete-orphan")
    skills = relationship("CandidateSkill", back_populates="candidate", cascade="all, delete-orphan")

class WorkHistory(Base):
    __tablename__ = "work_history"

    id = Column(Integer, primary_key=True, index=True)
    candidate_id = Column(String, ForeignKey("candidates.id"))
    
    job_title = Column(String, nullable=True)
    company = Column(String, nullable=True)
    start_date = Column(String, nullable=True) # ISO format or free text: "Jan 2020"
    end_date = Column(String, nullable=True)
    is_current = Column(Boolean, default=False)
    duration_months = Column(Integer, nullable=True)
    responsibilities = Column(Text, nullable=True) # Stored as text or JSON string if list
    
    candidate = relationship("Candidate", back_populates="work_history")

class Education(Base):
    __tablename__ = "education"

    id = Column(Integer, primary_key=True, index=True)
    candidate_id = Column(String, ForeignKey("candidates.id"))
    
    details = Column(String, nullable=True) # Degree | Institution
    degree = Column(String, nullable=True)
    field_of_study = Column(String, nullable=True)
    institution = Column(String, nullable=True)
    graduation_year = Column(Integer, nullable=True)
    gpa = Column(String, nullable=True)
    
    candidate = relationship("Candidate", back_populates="education")

class Skill(Base):
    __tablename__ = "skills"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, unique=True, index=True)
    category = Column(String, nullable=True) # programming_languages, frameworks, etc.
    
    candidate_links = relationship("CandidateSkill", back_populates="skill")

class CandidateSkill(Base):
    __tablename__ = "candidate_skills"

    id = Column(Integer, primary_key=True, index=True)
    candidate_id = Column(String, ForeignKey("candidates.id"))
    skill_id = Column(Integer, ForeignKey("skills.id"))
    
    proficiency = Column(String, nullable=True) # expert, advanced, intermediate
    mention_count = Column(Integer, default=1)
    is_primary = Column(Boolean, default=False)
    
    candidate = relationship("Candidate", back_populates="skills")
    skill = relationship("Skill", back_populates="candidate_links")
