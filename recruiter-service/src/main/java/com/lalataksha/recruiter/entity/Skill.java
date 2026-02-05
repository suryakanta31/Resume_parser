package com.lalataksha.recruiter.entity;

import jakarta.persistence.*;
import lombok.Data;
import java.util.List;

@Entity
@Table(name = "skills")
@Data
public class Skill {

    @Id
    @GeneratedValue(strategy = GenerationType.IDENTITY)
    private Integer id;

    @Column(unique = true)
    private String name;

    private String category;

    @OneToMany(mappedBy = "skill")
    @com.fasterxml.jackson.annotation.JsonIgnore
    private List<CandidateSkill> candidateLinks;
}
