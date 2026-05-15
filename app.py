import json
import google.generativeai as genai
import os

# =========================================
# GEMINI API KEY
# =========================================

API_KEY = "AIzaSyBhIiX_1uKLXW5o9IWjx4ahdGy1muIw3JE"

genai.configure(api_key=API_KEY)

model = genai.GenerativeModel("gemini-2.5-flash")

# =========================================
# INPUT JSON FILES
# =========================================

resume_json_path = input("Enter Resume JSON File Path: ").strip()
jd_json_path = input("Enter JD JSON File Path: ").strip()

# =========================================
# CHECK FILES
# =========================================

if not os.path.exists(resume_json_path):

    print("\nResume JSON File Not Found")
    exit()

if not os.path.exists(jd_json_path):

    print("\nJD JSON File Not Found")
    exit()

# =========================================
# LOAD JSON FILES
# =========================================

try:

    with open(resume_json_path, "r", encoding="utf-8") as file:
        resume_data = json.load(file)

    with open(jd_json_path, "r", encoding="utf-8") as file:
        jd_data = json.load(file)

except Exception as e:

    print("\nJSON Loading Error")
    print(e)
    exit()

# =========================================
# SHOW LOADED DATA
# =========================================

print("\nResume and JD Loaded Successfully\n")

# =========================================
# GEMINI ANALYSIS PROMPT
# =========================================

prompt = f"""
You are an advanced AI Resume vs Job Description Comparison Agent.

Your task is to compare the candidate resume with the job description.

Analyze deeply:
1. Skill Matching
2. Technology Matching
3. Experience Matching
4. Education Matching
5. ATS Compatibility
6. Project Relevance
7. Missing Skills
8. Missing Technologies
9. Missing Certifications
10. Job Eligibility

Return ONLY VALID JSON.

Do not add markdown.
Do not add explanations.
Do not add extra text.

Required JSON Structure:

{{
    "candidate_name": "",
    "job_title": "",
    "overall_eligibility_percentage": "",
    "ats_score": "",
    "eligible_for_job": "",
    "skill_match_percentage": "",
    "experience_match_percentage": "",
    "education_match": "",
    
    "matching_skills": [],
    "missing_skills": [],
    
    "matching_technologies": [],
    "missing_technologies": [],
    
    "strong_points": [],
    "weak_areas": [],
    
    "recommended_skills_to_learn": [],
    "recommended_certifications": [],
    "recommended_projects": [],
    
    "interview_preparation_topics": [],
    
    "final_suggestion": ""
}}

Resume JSON:
{json.dumps(resume_data, indent=2)}

Job Description JSON:
{json.dumps(jd_data, indent=2)}
"""

# =========================================
# SEND TO GEMINI
# =========================================

print("Analyzing Candidate Eligibility...\n")

try:

    response = model.generate_content(prompt)

    result_text = response.text

except Exception as e:

    print("\nGemini API Error")
    print(e)
    exit()

# =========================================
# CLEAN RESPONSE
# =========================================

result_text = result_text.replace("```json", "")
result_text = result_text.replace("```", "")
result_text = result_text.strip()

# =========================================
# CONVERT TO JSON
# =========================================

try:

    analysis = json.loads(result_text)

    # =====================================
    # PRINT ANALYSIS
    # =====================================

    print("\n========== ELIGIBILITY ANALYSIS ==========\n")

    print(json.dumps(analysis, indent=4))

    # =====================================
    # SAVE OUTPUT JSON
    # =====================================

    output_file = "eligibility_analysis.json"

    with open(output_file, "w", encoding="utf-8") as file:
        json.dump(analysis, file, indent=4, ensure_ascii=False)

    print(f"\nEligibility Analysis Saved -> {output_file}")

    # =====================================
    # SIMPLE SUMMARY
    # =====================================

    print("\n========== SUMMARY ==========\n")

    print("Candidate Name:",
          analysis.get("candidate_name", "N/A"))

    print("Job Title:",
          analysis.get("job_title", "N/A"))

    print("Eligibility:",
          analysis.get("overall_eligibility_percentage", "N/A"))

    print("ATS Score:",
          analysis.get("ats_score", "N/A"))

    print("Eligible:",
          analysis.get("eligible_for_job", "N/A"))

    print("\nSkills To Learn:")

    for skill in analysis.get("recommended_skills_to_learn", []):
        print("-", skill)

except Exception as e:

    print("\nJSON Parsing Error")
    print(e)

    print("\n========== RAW GEMINI OUTPUT ==========\n")

    print(result_text)