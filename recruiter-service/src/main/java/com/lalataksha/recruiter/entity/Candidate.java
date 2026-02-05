package com.lalataksha.recruiter.entity;

import jakarta.persistence.*;
import lombok.Data;
import java.util.List;

@Entity
@Table(name = "candidates")
@Data
public class Candidate {

    @Id
    private String id;

    @Column(name = "full_name")
    private String fullName;

    private String email;
    private String phone;

    @Column(name = "location_city")
    private String locationCity;

    @Column(name = "location_state")
    private String locationState;

    @Column(name = "location_country")
    private String locationCountry;

    @Column(name = "resume_file_path")
    private String resumeFilePath;

    @Column(name = "original_filename")
    private String originalFilename;

    @Column(name = "total_experience_years")
    private Double totalExperienceYears;

    @Column(name = "current_job_title")
    private String currentJobTitle;

    @Column(name = "current_company")
    private String currentCompany;

    @Column(name = "parsing_confidence")
    private Double parsingConfidence;

    @Column(name = "resume_quality_score")
    private Integer resumeQualityScore;

    @OneToMany(mappedBy = "candidate", fetch = FetchType.LAZY)
    private List<CandidateSkill> skills;

    // We can add other fields as needed, keeping it simple for search for now
}
