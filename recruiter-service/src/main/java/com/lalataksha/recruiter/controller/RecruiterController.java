package com.lalataksha.recruiter.controller;

import com.lalataksha.recruiter.entity.Candidate;
import com.lalataksha.recruiter.service.RecruiterService;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.data.domain.Page;
import org.springframework.data.domain.PageRequest;
import org.springframework.data.domain.Sort;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.*;

import java.util.List;

@RestController
@RequestMapping("/api/recruiter")
@CrossOrigin(origins = "*") // Allow frontend to call
public class RecruiterController {

    @Autowired
    private RecruiterService recruiterService;

    @GetMapping("/search")
    public ResponseEntity<Page<Candidate>> searchCandidates(
            @RequestParam(required = false) List<String> skills,
            @RequestParam(required = false) Double minExperience,
            @RequestParam(required = false) Double maxExperience,
            @RequestParam(required = false) Integer minScore,
            @RequestParam(defaultValue = "0") int page,
            @RequestParam(defaultValue = "10") int size) {

        // Default sort is handled by custom query, but PageRequest requires a param if
        // we passed it purely.
        // Here our repository logic handles the custom order.
        return ResponseEntity.ok(recruiterService.searchCandidates(skills, minExperience, maxExperience, minScore,
                PageRequest.of(page, size)));
    }

    @GetMapping("/candidate/{id}")
    public ResponseEntity<Candidate> getCandidate(@PathVariable String id) {
        Candidate candidate = recruiterService.getCandidate(id);
        if (candidate != null) {
            return ResponseEntity.ok(candidate);
        }
        return ResponseEntity.notFound().build();
    }
}
