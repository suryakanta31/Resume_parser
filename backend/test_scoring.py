from services.parsing.scoring_engine import ScoringEngine
import json

# Scenario 1: Perfect Resume
perfect_data = {
    "personal_info": {
        "full_name": "John Doe",
        "email": "john@example.com",
        "phone": "1234567890",
        "urls": ["http://linkedin.com/in/johndoe"]
    },
    "skills": ["Python", "Java", "SQL", "React", "Docker", "AWS", "Git", "CI/CD", "Agile", "Linux"],
    "work_history": [
        {
            "job_title": "Software Engineer",
            "company": "Tech Corp",
            "start_date": "2020-01-01",
            "description": "Developed key features for the main platform using Python and React. Improved performance by 30%."
        },
         {
            "job_title": "Junior Developer",
            "company": "Startup Inc",
            "start_date": "2018-01-01",
            "description": "Assisted in frontend development and bug fixing."
        }
    ],
    "projects": [{"name": "Side Project"}],
    "education": [{"degree": "BS CS"}],
    "metadata": {
        "_debug": {
            "detected_sections": ["experience", "education", "skills", "projects", "summary"]
        }
    }
}

# Scenario 2: Poor Resume
poor_data = {
    "personal_info": {
        "email": "anon@example.com"
    },
    "skills": ["Word"],
    "work_history": [],
    "projects": [],
    "education": [],
    "metadata": {
        "_debug": {
            "detected_sections": ["summary"]
        }
    }
}

def test_scoring():
    print("--- Testing Perfect Resume ---")
    score1 = ScoringEngine.calculate_score(perfect_data)
    print(json.dumps(score1, indent=2))
    
    print("\n--- Testing Poor Resume ---")
    score2 = ScoringEngine.calculate_score(poor_data)
    print(json.dumps(score2, indent=2))

if __name__ == "__main__":
    test_scoring()
