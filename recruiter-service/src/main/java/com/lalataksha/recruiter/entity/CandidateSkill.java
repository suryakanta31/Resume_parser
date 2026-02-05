package com.lalataksha.recruiter.entity;

import jakarta.persistence.*;
import lombok.Data;

@Entity
@Table(name = "candidate_skills")
@Data
public class CandidateSkill {

    @Id
    @GeneratedValue(strategy = GenerationType.IDENTITY)
    private Integer id;

    @ManyToOne
    @JoinColumn(name = "candidate_id")
    @com.fasterxml.jackson.annotation.JsonIgnore
    private Candidate candidate;

    @ManyToOne
    @JoinColumn(name = "skill_id")
    private Skill skill;

    private String proficiency;

    @Column(name = "mention_count")
    private Integer mentionCount;

    @Column(name = "is_primary")
    private Boolean isPrimary;
}
