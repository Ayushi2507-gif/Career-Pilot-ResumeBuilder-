from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS
import google.generativeai as genai
import os
from dotenv import load_dotenv

# .env file se environment variables load karo
load_dotenv()

app = Flask(__name__)
CORS(app)  # taaki frontend (jo alag port pe chalega) backend se baat kar sake

# Gemini configure karo
genai.configure(api_key=os.getenv("GEMINI_API_KEY"))
model = genai.GenerativeModel("gemini-flash-latest")

# ---------------------------------------------------
# Category ke hisaab se questions (English)
# ---------------------------------------------------
QUESTIONS = {
    "student_fresher": [
        {"key": "name", "question": "What is your full name?"},
        {"key": "college", "question": "What is the name of your college/university?"},
        {"key": "degree", "question": "What degree/course are you pursuing or completed? (e.g., B.Tech Computer Science)"},
        {"key": "graduation_year", "question": "What is your graduation year (or expected graduation year)?"},
        {"key": "cgpa", "question": "What is your CGPA or percentage? (optional, type 'skip' if you don't want to add this)"},
        {"key": "email", "question": "What is your email address?"},
        {"key": "phone", "question": "What is your phone number?"},
        {"key": "github", "question": "Please share your GitHub profile link."},
        {"key": "linkedin", "question": "Please share your LinkedIn profile link."},
        {"key": "skills", "question": "What are your technical skills? Please mention them with context if possible (e.g., Languages: Python, C++; Frontend: React, HTML; Databases: MySQL)"},
        {"key": "projects", "question": "What projects have you worked on? Please describe them in detail."},
        {"key": "internships", "question": "Have you done any internships? If yes, please mention the company and your role."},
        {"key": "certifications", "question": "Have you completed any certifications or courses?"},
        {"key": "achievements", "question": "Do you have any achievements or awards to mention?"}
    ],
    "working_professional": [
        {"key": "name", "question": "What is your full name?"},
        {"key": "email", "question": "What is your email address?"},
        {"key": "github", "question": "Please share your GitHub profile link."},
        {"key": "linkedin", "question": "Please share your LinkedIn profile link."},
        {"key": "college", "question": "What is the name of your college/university?"},
        {"key": "degree", "question": "What degree did you complete?"},
        {"key": "graduation_year", "question": "What year did you graduate?"},
        {"key": "phone", "question": "What is your phone number?"},
        {"key": "experience", "question": "Please describe your past work experience — company, role, and duration."},
        {"key": "skills", "question": "What are your main technical/professional skills?"},
        {"key": "achievements", "question": "Any major achievements or impact during your work?"}
    ]
}

# User sessions store karne ke liye (abhi simple in-memory, baad me DB use karenge)
user_sessions = {}

# ---------------------------------------------------
# Home route — check karne ke liye server chal raha hai ya nahi
# ---------------------------------------------------
@app.route("/")
def home():
    return send_from_directory(app.root_path, "index.html")

@app.route("/<filename>")
def serve_frontend(filename):
    if filename.endswith((".html", ".css", ".js")):
        return send_from_directory(app.root_path, filename)
    return jsonify({"error": "File not found"}), 404

# ---------------------------------------------------
# Chat start — after category selection,the calls started
# ---------------------------------------------------
@app.route("/start-chat", methods=["POST"])
def start_chat():
    data = request.json
    user_id = data.get("user_id")
    category = data.get("category")  # "student_fresher" ya "working_professional"

    if category not in QUESTIONS:
        return jsonify({"error": "Invalid category"}), 400

    user_sessions[user_id] = {
        "category": category,
        "current_step": 0,
        "answers": {}
    }

    first_question = QUESTIONS[category][0]["question"]
    first_key = QUESTIONS[category][0]["key"]
    return jsonify({"question": first_question, "key": first_key, "step": 0})

# ---------------------------------------------------
# Har answer ke baad agla question dega
# ---------------------------------------------------
@app.route("/chat-step", methods=["POST"])
def chat_step():
    data = request.json
    user_id = data.get("user_id")
    answer = data.get("answer")

    session = user_sessions.get(user_id)
    if not session:
        return jsonify({"error": "Session nahi mili, pehle /start-chat call karo"}), 400

    category = session["category"]
    questions = QUESTIONS[category]
    current_step = session["current_step"]

    # Pichla answer save karo
    current_key = questions[current_step]["key"]
    session["answers"][current_key] = answer

    # Agla step
    next_step = current_step + 1

    if next_step >= len(questions):
        session["current_step"] = next_step
        return jsonify({
            "done": True,
            "message": "Saari information mil gayi! Ab resume generate karte hain.",
            "collected_data": session["answers"]
        })

    session["current_step"] = next_step
    next_question = questions[next_step]["question"]
    next_key = questions[next_step]["key"]
    return jsonify({"question": next_question, "key": next_key, "step": next_step, "done": False})

# ---------------------------------------------------
# Gemini test endpoint — sirf check karne ke liye ki API key kaam kar rahi hai
# ---------------------------------------------------
@app.route("/test-gemini", methods=["POST"])
def test_gemini():
    data = request.json
    prompt = data.get("prompt", "Say hello in one line.")

    try:
        response = model.generate_content(prompt)
        return jsonify({
            "success": True,
            "reply": response.text
        })
    except Exception as e:
        return jsonify({
            "success": False,
            "error": str(e)
        }), 500

# ---------------------------------------------------
# Project follow-up ke liye temporary storage
# ---------------------------------------------------
project_followup_sessions = {}

# ---------------------------------------------------
# Step A: Follow-up questions generate karo (agar project answer chhota/vague ho)
# ---------------------------------------------------
@app.route("/generate-followup", methods=["POST"])
def generate_followup():
    data = request.json
    user_id = data.get("user_id")
    project_answer = data.get("project_answer")

    prompt = f"""
The user is building a resume and described a project like this: "{project_answer}"

This description is too short or vague for a professional resume.
Generate exactly 2-3 short follow-up questions (in English only) that would help gather
enough detail to write a strong, ATS-friendly resume bullet point.
Return ONLY the questions as a numbered list (1. 2. 3.), nothing else — no intro, no explanation.
"""

    try:
        response = model.generate_content(prompt)
        questions_text = response.text.strip()

        # Numbered list ko Python list me convert karo
        questions_list = []
        for line in questions_text.split("\n"):
            line = line.strip()
            if line and line[0].isdigit():
                # "1. Question text" -> "Question text"
                clean_question = line.split(".", 1)[-1].strip()
                questions_list.append(clean_question)

        # Session me save karo taaki next step me use ho sake
        project_followup_sessions[user_id] = {
            "original_answer": project_answer,
            "followup_questions": questions_list,
            "followup_answers": [],
            "current_followup_step": 0
        }

        if len(questions_list) == 0:
            return jsonify({"error": "Could not generate follow-up questions"}), 500

        return jsonify({
            "followup_needed": True,
            "first_question": questions_list[0],
            "total_questions": len(questions_list)
        })

    except Exception as e:
        return jsonify({"error": str(e)}), 500


# ---------------------------------------------------
# Step B: Har follow-up answer collect karo, phir final description banao
# ---------------------------------------------------
@app.route("/followup-step", methods=["POST"])
def followup_step():
    data = request.json
    user_id = data.get("user_id")
    answer = data.get("answer")

    session = project_followup_sessions.get(user_id)
    if not session:
        return jsonify({"error": "No follow-up session found. Call /generate-followup first."}), 400

    session["followup_answers"].append(answer)
    next_step = session["current_followup_step"] + 1
    session["current_followup_step"] = next_step

    # Agar aur questions baaki hain
    if next_step < len(session["followup_questions"]):
        return jsonify({
            "done": False,
            "next_question": session["followup_questions"][next_step]
        })

    # Sab answers mil gaye — ab final polished description banao
    combined_info = f"Original description: {session['original_answer']}\n"
    for q, a in zip(session["followup_questions"], session["followup_answers"]):
        combined_info += f"{q}: {a}\n"

    prompt = f"""
Using the following information about a project, write ONE polished, professional,
ATS-friendly resume bullet point (in English only). Keep it concise (1-2 lines),
use strong action verbs, and include measurable impact if mentioned.
Return ONLY the final bullet point text, nothing else.

{combined_info}
"""

    try:
        response = model.generate_content(prompt)
        final_description = response.text.strip()

        # Cleanup - session khatam karo
        del project_followup_sessions[user_id]

        return jsonify({
            "done": True,
            "final_project_description": final_description
        })
    except Exception as e:
        return jsonify({"error": str(e)}), 500

# ---------------------------------------------------
# Resume generate karo — saara collected data leke
# ---------------------------------------------------
@app.route("/generate-resume", methods=["POST"])
def generate_resume():
    data = request.json
    user_id = data.get("user_id")
    resume_data = data.get("resume_data")  # collected_data jo /chat-step se mila tha

    if not resume_data:
        return jsonify({"error": "resume_data is required"}), 400

    prompt = f"""
You are a professional resume writer. Using the information below, generate a clean,
well-structured, ATS-friendly resume in Markdown format.

Rules:
- Use clear section headings: EDUCATION, TECHNICAL SKILLS, PROJECTS, INTERNSHIPS, 
  CERTIFICATIONS, ACHIEVEMENTS (only include sections where data is available)
- Under TECHNICAL SKILLS, intelligently group the skills into relevant categories 
  based on what they are (for example: Languages, Frontend, Backend, Databases, 
  Tools & Platforms, or similar categories that fit the actual skills provided). 
  Use bold sub-labels for each category (e.g., "**Languages:** Python, C++"). 
  Only create categories that make sense for the given skills — do not force 
  categories that don't apply.
- Use bullet points for details under each entry (start with strong action verbs)
- Keep language professional and concise, in English only
- Automatically fix any spelling, grammar, or punctuation mistakes in the input 
  while fully preserving the original meaning and facts (do not change names, 
  numbers, company names, or technical terms)
- Do NOT invent any information that isn't provided below
- Do NOT add commentary, explanations, or notes — return ONLY the resume content in Markdown
- Format GitHub and LinkedIn as Markdown links exactly like this: 
  [GitHub](https://github.com/username) and [LinkedIn](https://linkedin.com/in/username) 
  — always include the full https:// URL, never show them as plain text
- Place the EDUCATION section right after the header, before TECHNICAL SKILLS



Candidate Information:
Name: {resume_data.get('name', '')}
Email: {resume_data.get('email', '')}
College/University: {resume_data.get('college', '')}
Degree: {resume_data.get('degree', '')}
Graduation Year: {resume_data.get('graduation_year', '')}
CGPA/Percentage: {resume_data.get('cgpa', '')}
Phone: {resume_data.get('phone', '')}
GitHub: {resume_data.get('github', '')}
LinkedIn: {resume_data.get('linkedin', '')}
Skills: {resume_data.get('skills', '')}
Projects: {resume_data.get('projects', '')}
Internships: {resume_data.get('internships', '')}
Certifications: {resume_data.get('certifications', '')}
Achievements: {resume_data.get('achievements', '')}
Experience (if working professional): {resume_data.get('experience', '')}
"""

    try:
        response = model.generate_content(prompt)
        resume_markdown = response.text.strip()

        return jsonify({
            "success": True,
            "resume_markdown": resume_markdown
        })
    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500

# ---------------------------------------------------
# ATS Score — Quality-based calculation
# ---------------------------------------------------

FIELD_WEIGHTS = {
    "name": 5,
    "email": 5,
    "phone": 5,
    "college": 8,
    "degree": 7,
    "github": 12,
    "linkedin": 12,
    "skills": 13,
    "projects": 13,
    "internships": 8,
    "certifications": 6,
    "achievements": 6
}

# Har field ke liye minimum quality check
def check_field_quality(field, value):
    """
    Returns (points_earned_ratio, feedback_message_or_None)
    points_earned_ratio: 1.0 = full marks, 0.5 = half marks, 0 = no marks
    """
    if not value or not str(value).strip():
        return 0, f"Add your {field} — this section is completely missing."

    value = str(value).strip()

    if field in ("name", "email", "phone", "college", "degree", "graduation_year"):
        return 1.0, None

    if field in ("github", "linkedin"):
        if "http" in value or "." in value:
            return 1.0, None
        return 0.5, f"Your {field} looks incomplete — make sure it's a valid full link."

    if field == "skills":
        skill_count = len([s for s in value.split(",") if s.strip()])
        if skill_count >= 4:
            return 1.0, None
        elif skill_count >= 2:
            return 0.6, "Add a few more skills — recruiters scan for a wider range of keywords."
        else:
            return 0.3, "Your skills list is too short — add more relevant technical skills."

    if field == "projects":
        word_count = len(value.split())
        if word_count >= 15:
            return 1.0, None
        elif word_count >= 6:
            return 0.6, "Your project description is a bit short — add more detail about impact or tools used."
        else:
            return 0.3, "Your project description is too short to be effective — describe what you built and its impact."

    if field == "internships":
        word_count = len(value.split())
        if word_count >= 8:
            return 1.0, None
        elif word_count >= 3:
            return 0.6, "Add a bit more detail about your internship role and responsibilities."
        else:
            return 0.3, "Your internship description is too brief — mention the company and what you did."

    if field in ("certifications", "achievements"):
        word_count = len(value.split())
        if word_count >= 3:
            return 1.0, None
        else:
            return 0.5, f"Add more detail to your {field} — mention the name/context clearly."

    return 1.0, None


@app.route("/calculate-score", methods=["POST"])
def calculate_score():
    data = request.json
    resume_data = data.get("resume_data")

    if not resume_data:
        return jsonify({"error": "resume_data is required"}), 400

    total_score = 0
    missing_fields = []

    for field, weight in FIELD_WEIGHTS.items():
        value = resume_data.get(field)
        ratio, message = check_field_quality(field, value)

        earned = round(weight * ratio)
        total_score += earned

        if message:  # koi improvement suggestion hai
            missing_fields.append({
                "field": field,
                "message": message
            })

    return jsonify({
        "ats_score": total_score,
        "missing_fields": missing_fields,
        "has_missing_fields": len(missing_fields) > 0
    })

# ---------------------------------------------------
# Missing fields ko dubara poochna (jab user YES bole)
# ---------------------------------------------------

# Same QUESTIONS dictionary se har field ka original question nikalne ke liye
def get_question_text(field_key):
    for category_questions in QUESTIONS.values():
        for q in category_questions:
            if q["key"] == field_key:
                return q["question"]
    return f"Please provide your {field_key}."

refill_sessions = {}

@app.route("/start-refill", methods=["POST"])
def start_refill():
    data = request.json
    user_id = data.get("user_id")
    missing_fields = data.get("missing_fields")  # /calculate-score se mili list
    existing_resume_data = data.get("resume_data")  # abhi tak ka poora data

    if not missing_fields:
        return jsonify({"error": "missing_fields is required"}), 400

    field_keys = [item["field"] for item in missing_fields]

    refill_sessions[user_id] = {
        "fields_to_ask": field_keys,
        "current_step": 0,
        "resume_data": existing_resume_data
    }

    first_field = field_keys[0]
    first_question = get_question_text(first_field)

    return jsonify({
        "question": first_question,
        "step": 0,
        "total": len(field_keys)
    })


@app.route("/refill-step", methods=["POST"])
def refill_step():
    data = request.json
    user_id = data.get("user_id")
    answer = data.get("answer")

    session = refill_sessions.get(user_id)
    if not session:
        return jsonify({"error": "No refill session found. Call /start-refill first."}), 400

    current_step = session["current_step"]
    current_field = session["fields_to_ask"][current_step]

    # Answer ko resume_data me update karo
    session["resume_data"][current_field] = answer

    next_step = current_step + 1

    if next_step >= len(session["fields_to_ask"]):
        # Saare missing fields fill ho gaye
        updated_resume_data = session["resume_data"]
        del refill_sessions[user_id]

        return jsonify({
            "done": True,
            "message": "All missing fields updated! Recalculate score and regenerate resume now.",
            "updated_resume_data": updated_resume_data
        })

    session["current_step"] = next_step
    next_field = session["fields_to_ask"][next_step]
    next_question = get_question_text(next_field)

    return jsonify({
        "done": False,
        "question": next_question,
        "step": next_step
    })


# ---------------------------------------------------
# Settings: View / Delete user data
# ---------------------------------------------------

@app.route("/my-data", methods=["POST"])
def my_data():
    data = request.json
    user_id = data.get("user_id")

    session = user_sessions.get(user_id)
    if not session:
        return jsonify({"error": "No data found for this user"}), 404

    return jsonify({
        "user_id": user_id,
        "data": session.get("answers", {})
    })


@app.route("/delete-my-data", methods=["POST"])
def delete_my_data():
    data = request.json
    user_id = data.get("user_id")

    if user_id in user_sessions:
        del user_sessions[user_id]

    return jsonify({
        "success": True,
        "message": "Your data has been deleted successfully."
    })

# ---------------------------------------------------
# Server run karo
# ---------------------------------------------------
if __name__ == "__main__":
    app.run(debug=True, port=5001)