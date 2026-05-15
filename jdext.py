import pdfplumber
import docx
import google.generativeai as genai
import json
import os

# =========================================
# GEMINI API KEY
# =========================================

API_KEY = "AIzaSyBhIiX_1uKLXW5o9IWjx4ahdGy1muIw3JE"

genai.configure(api_key=API_KEY)

model = genai.GenerativeModel("gemini-2.5-flash")

# =========================================
# INPUT JD FILE PATH
# =========================================

jd_path = input("Enter JD File Path (PDF/DOCX/TXT): ").strip()

# =========================================
# CHECK FILE EXISTS
# =========================================

if not os.path.exists(jd_path):

    print("\nFile Not Found")
    exit()

# =========================================
# PDF TEXT EXTRACTION
# =========================================

def extract_pdf_text(path):

    text = ""

    try:

        with pdfplumber.open(path) as pdf:

            print(f"\nTotal Pages Found: {len(pdf.pages)}\n")

            for i, page in enumerate(pdf.pages):

                page_text = page.extract_text()

                if page_text:
                    text += page_text + "\n"

                print(f"Processed Page {i+1}")

    except Exception as e:

        print("PDF Extraction Error:", e)

    return text

# =========================================
# DOCX TEXT EXTRACTION
# =========================================

def extract_docx_text(path):

    text = ""

    try:

        document = docx.Document(path)

        for para in document.paragraphs:

            if para.text.strip():
                text += para.text + "\n"

    except Exception as e:

        print("DOCX Extraction Error:", e)

    return text

# =========================================
# TXT TEXT EXTRACTION
# =========================================

def extract_txt_text(path):

    text = ""

    try:

        with open(path, "r", encoding="utf-8") as file:
            text = file.read()

    except Exception as e:

        print("TXT Extraction Error:", e)

    return text

# =========================================
# LOAD JD TEXT
# =========================================

jd_text = ""

if jd_path.lower().endswith(".pdf"):

    print("\nReading PDF JD...\n")

    jd_text = extract_pdf_text(jd_path)

elif jd_path.lower().endswith(".docx"):

    print("\nReading DOCX JD...\n")

    jd_text = extract_docx_text(jd_path)

elif jd_path.lower().endswith(".txt"):

    print("\nReading TXT JD...\n")

    jd_text = extract_txt_text(jd_path)

else:

    print("\nUnsupported File Format")
    print("Supported: PDF, DOCX, TXT")
    exit()

# =========================================
# CHECK EMPTY TEXT
# =========================================

if not jd_text.strip():

    print("\nNo Text Extracted From File")

    print("\nPossible Reasons:")
    print("1. PDF is scanned image")
    print("2. Empty file")
    print("3. Corrupted file")

    exit()

# =========================================
# SHOW EXTRACTED TEXT PREVIEW
# =========================================

print("\n========== EXTRACTED TEXT PREVIEW ==========\n")

print(jd_text[:1500])

print("\n===========================================\n")

# =========================================
# GEMINI PROMPT
# =========================================

prompt = f"""
You are an advanced AI Job Description Analyzer Agent.

Analyze this Job Description carefully.

Extract all important details.

Return ONLY VALID JSON.

Do not add markdown.
Do not add explanation.
Do not add extra text.

Required JSON Structure:

{{
    "job_title": "",
    "company_name": "",
    "location": "",
    "employment_type": "",
    "experience_required": "",
    "salary_range": "",
    "required_skills": [],
    "preferred_skills": [],
    "technologies": [],
    "responsibilities": [],
    "qualifications": [],
    "education_required": "",
    "certifications": [],
    "tools_platforms": [],
    "soft_skills": [],
    "keywords": [],
    "job_summary": ""
}}

Job Description Text:
{jd_text}
"""

# =========================================
# SEND TO GEMINI
# =========================================

print("Analyzing JD Using Gemini AI...\n")

try:

    response = model.generate_content(prompt)

    result_text = response.text

except Exception as e:

    print("Gemini API Error:", e)
    exit()

# =========================================
# CLEAN RESPONSE
# =========================================

result_text = result_text.replace("```json", "")
result_text = result_text.replace("```", "")
result_text = result_text.strip()

# =========================================
# PARSE JSON
# =========================================

try:

    data = json.loads(result_text)

    # =====================================
    # PRINT RESULT
    # =====================================

    print("\n========== JD ANALYSIS ==========\n")

    print(json.dumps(data, indent=4))

    # =====================================
    # SAVE JSON
    # =====================================

    output_file = "jd_data.json"

    with open(output_file, "w", encoding="utf-8") as file:
        json.dump(data, file, indent=4, ensure_ascii=False)

    print(f"\nJSON Saved Successfully -> {output_file}")

except Exception as e:

    print("\nJSON Parsing Error")
    print(e)

    print("\n========== RAW GEMINI OUTPUT ==========\n")

    print(result_text)