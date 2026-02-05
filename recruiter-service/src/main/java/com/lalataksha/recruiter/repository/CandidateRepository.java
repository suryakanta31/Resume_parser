package com.lalataksha.recruiter.repository;

import com.lalataksha.recruiter.entity.Candidate;
import org.springframework.data.domain.Page;
import org.springframework.data.domain.Pageable;
import org.springframework.data.jpa.repository.JpaRepository;
import org.springframework.data.jpa.repository.Query;
import org.springframework.data.repository.query.Param;
import org.springframework.stereotype.Repository;

import java.util.List;

@Repository
public interface CandidateRepository extends JpaRepository<Candidate, String> {

    @Query("SELECT c FROM Candidate c " +
            "JOIN c.skills cs " +
            "JOIN cs.skill s " +
            "WHERE lower(s.name) IN :skills " +
            "AND (:minExp IS NULL OR c.totalExperienceYears >= :minExp) " +
            "AND (:maxExp IS NULL OR c.totalExperienceYears <= :maxExp) " +
            "GROUP BY c.id " +
            "ORDER BY COUNT(DISTINCT s.id) DESC, c.totalExperienceYears DESC")
    Page<Candidate> findBySkillsAndExperience(
            @Param("skills") List<String> skills,
            @Param("minExp") Double minExp,
            @Param("maxExp") Double maxExp,
            Pageable pageable);

    @Query("SELECT c FROM Candidate c " +
            "WHERE (:minExp IS NULL OR c.totalExperienceYears >= :minExp) " +
            "AND (:maxExp IS NULL OR c.totalExperienceYears <= :maxExp) " +
            "ORDER BY c.totalExperienceYears DESC")
    Page<Candidate> findAllByExperience(
            @Param("minExp") Double minExp,
            @Param("maxExp") Double maxExp,
            Pageable pageable);
}
