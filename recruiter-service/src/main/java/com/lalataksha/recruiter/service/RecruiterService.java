package com.lalataksha.recruiter.service;

import com.lalataksha.recruiter.entity.Candidate;
import com.lalataksha.recruiter.repository.CandidateRepository;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.data.domain.Page;
import org.springframework.data.domain.Pageable;
import org.springframework.stereotype.Service;

import java.util.List;
import java.util.stream.Collectors;

@Service
public class RecruiterService {

    @Autowired
    private CandidateRepository candidateRepository;

    public Page<Candidate> searchCandidates(List<String> skills, Double minExperience, Double maxExperience,
            Integer minScore,
            Pageable pageable) {

        // Relax maxExperience to be inclusive (e.g. 15 -> 15.99)
        Double adjustedMaxInfo = maxExperience;
        if (adjustedMaxInfo != null) {
            adjustedMaxInfo += 0.99;
        }

        if (skills != null && !skills.isEmpty()) {
            // Lowercase matching
            List<String> lowerSkills = skills.stream()
                    .map(String::toLowerCase)
                    .collect(Collectors.toList());
            return candidateRepository.findBySkillsAndExperience(lowerSkills, minExperience, adjustedMaxInfo, minScore,
                    pageable);
        } else {
            return candidateRepository.findAllByExperience(minExperience, adjustedMaxInfo, minScore, pageable);
        }
    }

    public Candidate getCandidate(String id) {
        return candidateRepository.findById(id).orElse(null);
    }
}
