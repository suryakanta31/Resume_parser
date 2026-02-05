from services.parsing import parser
import json
import time

# 1. Create a large resume (approx 10 pages)
# A typical page has ~300-500 words. 10 pages ~ 4000 words.
# We will repeat a block many times.

header = """
JONATHAN LONGNAME
jonathan.long.name.test@example.com
(555) 999-8888
linkedin.com/in/jonathanlongnametest

PROFESSIONAL SUMMARY
Highly experienced professional with over 20 years of experience in Software Engineering, Architecture, and Cloud Systems.
Looking for a challenging role.
"""

job_block = """
Senior Principal Architect
Global Tech Solutions - New York, NY
Jan 2015 - Present
- Designed high-scale distributed systems handling 1M+ RPS.
- Managed a cross-functional team of 50+ engineers.
- Migrated legacy monoliths to microservices architecture.
- Optimized database performance reducing latency by 40%.
- Implemented CI/CD pipelines achieving daily deployments.
- Mentored junior and senior developers.
- Technologies: Python, Go, Kubernetes, AWS, Kafka.

"""

education_block = """
Master of Computer Science
Massachusetts Institute of Technology (MIT)
2010

Bachelor of Science in Computer Engineering
University of California, Berkeley
2008
"""

# Repeat job block 20 times (approx 20 jobs over 10 pages)
large_resume_text = header + "\nEXPERIENCE\n" + (job_block * 20) + "\nEDUCATION\n" + education_block + "\nSKILLS\nPython, Java, Go, C++, Kubernetes, Docker, AWS, Azure, GCP, SQL, NoSQL, Redis, Kafka, React, Angular, Vue, Node.js"

def test_large_resume():
    print(f"Testing Large Resume Parsing...")
    print(f"Text Length: {len(large_resume_text)} characters")
    print(f"Estimated Pages: {len(large_resume_text) / 3000:.1f} (assuming 3000 chars/page)")
    
    start_time = time.time()
    try:
        # Mock file path
        result = parser.parse(large_resume_text, "large_resume.pdf") 
        end_time = time.time()
        
        duration = end_time - start_time
        print(f"\n✅ Parsing Completed in {duration:.2f} seconds")
        
        # Verify specific counts
        work_count = len(result["work_history"])
        print(f"Work History Items Found: {work_count}")
        
        if work_count >= 20:
             print("✅ Successfully extracted all/most job blocks.")
        else:
             print(f"⚠️ Warning: Expected ~20 jobs, found {work_count}")

        print("\n--- PERFORMANCE METRICS ---")
        print(f"Characters per second: {len(large_resume_text)/duration:.0f}")
        
    except Exception as e:
        print(f"\n❌ FAILED: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    test_large_resume()
