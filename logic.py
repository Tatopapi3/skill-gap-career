# logic.py

import os
from dotenv import load_dotenv
import google.generativeai as genai

# -----------------------------------------
# LOAD ENVIRONMENT VARIABLES
# -----------------------------------------
load_dotenv()

MODEL_NAME = "gemini-pro"


def _mock_analyze_gaps(current_skills: str, target_role: str) -> dict:
    """Mock response when no API key - app works without key."""
    skills_list = [s.strip() for s in current_skills.split(",") if s.strip()]
    score = min(75, 40 + len(skills_list) * 5) if skills_list else 45
    return {
        "match_score": score,
        "future_outlook": {
            "role_evolution": f"{target_role} will see increased AI tool adoption over the next 12 months. Hybrid human-AI workflows will become standard.",
            "growing_roles_2030": ["AI Engineer", "Prompt Engineer", "GenAI Developer"],
            "declining_roles_2030": ["Manual data entry", "Basic content writing"],
            "augmentation_score": "High - AI augments this role significantly.",
        },
        "resilience_compass": {
            "ai_control_type": "Human-in-the-loop",
            "risk_level": "Medium",
            "resilience_score": 65,
            "agentic_shift": "Agents will handle routine tasks; humans focus on judgment and creativity.",
            "agent_recommendations": ["Learn prompt engineering", "Build AI tool fluency", "Develop domain expertise"],
            "wage_premium_factor": "1.2x for AI-skilled professionals",
            "salary_projection_2030": "Growth expected with AI skills.",
        },
        "gaps": [
            {"skill": "Prompt Engineering", "why_it_matters": "Essential for working with LLMs.", "ai_experience_level": "Beginner", "skill_tier": "Core", "salary_impact": "+15%", "certification": "Google AI Essentials"},
            {"skill": "Python", "why_it_matters": "Foundation for AI/ML roles.", "ai_experience_level": "Intermediate", "skill_tier": "Core", "salary_impact": "+20%", "certification": "PCAP"},
            {"skill": "LLM Basics", "why_it_matters": "Understand how ChatGPT, Claude work.", "ai_experience_level": "Beginner", "skill_tier": "Growing", "salary_impact": "+10%", "certification": "None required"},
        ],
        "career_path": {
            "Q1": f"Build foundational skills: Python basics, Prompt Engineering. Target: {target_role}.",
            "Q2": "Complete 1–2 projects using AI tools. Add to portfolio.",
            "Q3": "Learn LLM APIs (OpenAI/Google). Build a small app.",
            "Q4": "Apply for roles. Emphasize AI skills and projects.",
        },
    }


def _mock_resume_vs_job(resume_text: str, job_listing: str) -> dict:
    """Mock response when no API key - app works without key."""
    resume_lower = resume_text.lower()[:500]
    job_lower = job_listing.lower()[:500]
    # Simple keyword-based mock
    common = []
    if "python" in resume_lower and "python" in job_lower:
        common.append({"skill": "Python", "evidence": "Mentioned in resume", "relevance": "Required for role"})
    if "sql" in resume_lower and "sql" in job_lower:
        common.append({"skill": "SQL", "evidence": "Mentioned in resume", "relevance": "Data analysis"})
    if "communication" in resume_lower or "team" in resume_lower:
        common.append({"skill": "Communication", "evidence": "Implied in experience", "relevance": "Important for collaboration"})
    if not common:
        common = [{"skill": "Transferable skills", "evidence": "Review resume for soft skills", "relevance": "Highlight in interviews"}]

    return {
        "aligned_skills": common,
        "skills_to_highlight": [{"skill": "Relevant experience", "suggestion": "Reframe achievements using job keywords.", "current_mention": "Review resume"}],
        "gaps": [
            {"skill": "Prompt Engineering", "importance": "High", "why_needed": "Growing demand for AI literacy."},
            {"skill": "Python or SQL", "importance": "Medium", "why_needed": "Common in tech roles."},
        ],
        "how_to_address_gaps": [
            {"skill": "Prompt Engineering", "action": "Take free course at learnprompting.org", "resource": "learnprompting.org", "timeline": "2-4 weeks"},
            {"skill": "Technical skills", "action": "Practice with small projects", "resource": "learnpython.org", "timeline": "1-2 months"},
        ],
        "overall_match_score": 55,
        "summary": "Analysis based on keyword alignment. Focus on matching resume keywords to the job description and building the skills highlighted above.",
    }


def _get_configured_model():
    """Re-read API key and configure before each call (supports sidebar input)."""
    key = os.getenv("GEMINI_API_KEY", "").strip()
    if not key or key == "your-gemini-api-key-here":
        return None, "Add your Gemini API key in the sidebar (🔐 API Configuration) or in .env. Get one at: https://aistudio.google.com/app/apikey"
    genai.configure(api_key=key)
    return genai.GenerativeModel(MODEL_NAME), None


# =====================================================
#  PHASE 1 — AI 1-YEAR CAREER ANALYZER
# =====================================================
def analyze_gaps(current_skills: str, target_role: str) -> dict:
    """
    Uses Gemini to generate a 1-year career intelligence report.
    Returns a dict with:
      - match_score
      - future_outlook
      - resilience_compass
      - gaps (list)
      - career_path
    """

    prompt = f"""
You are a 1-year career intelligence engine.

User's current skills:
{current_skills}

User's target role:
{target_role}

1. Give a match score from 0–100.
2. Describe how this role will evolve over the next 12 months.
3. Provide a 'resilience compass' with:
   - ai_control_type
   - risk_level
   - resilience_score
   - agentic_shift
   - agent_recommendations (list)
   - wage_premium_factor
   - salary_projection_2030
4. List 3–5 key skill gaps. For each gap, include:
   - skill
   - why_it_matters
   - ai_experience_level
   - skill_tier
   - salary_impact
   - certification
5. Provide a 1-year career path with quarterly milestones (Q1, Q2, Q3, Q4) for the next 12 months.

Return ONLY a valid Python dict with keys:
["match_score", "future_outlook", "resilience_compass", "gaps", "career_path"].
"""

    model, err = _get_configured_model()
    if model is None:
        # No API key: return mock data so app works without key
        return _mock_analyze_gaps(current_skills, target_role)

    try:
        response = model.generate_content(prompt)
    except Exception as api_err:
        err_msg = str(api_err)
        if "API_KEY_INVALID" in err_msg or "API key not valid" in err_msg:
            return _mock_analyze_gaps(current_skills, target_role)
        raise

    try:
        return eval(response.text)
    except Exception as e:
        print("Error parsing analyze_gaps response:", e)
        return {
            "match_score": 0,
            "future_outlook": {},
            "resilience_compass": {},
            "gaps": [],
            "career_path": {}
        }


# =====================================================
#  RESUME VS JOB LISTING — CAREER COACH
# =====================================================
def analyze_resume_vs_job(resume_text: str, job_listing: str) -> dict:
    """
    Expert career coach: compares resume to job listing.
    Returns: aligned_skills, skills_to_highlight, gaps, how_to_address_gaps, overall_match_score, summary
    """
    prompt = f"""You are an expert career coach. Evaluate the user's resume against the job listing below.

RESUME:
{resume_text[:12000]}

JOB LISTING:
{job_listing[:8000]}

Provide a detailed evaluation. Return ONLY a valid Python dict with these exact keys:

1. "aligned_skills" - list of dicts, each with: "skill" (str), "evidence" (str), "relevance" (str)
2. "skills_to_highlight" - list of dicts, each with: "skill" (str), "suggestion" (str), "current_mention" (str)
3. "gaps" - list of dicts, each with: "skill" (str), "importance" (str), "why_needed" (str)
4. "how_to_address_gaps" - list of dicts, each with: "skill" (str), "action" (str), "resource" (str), "timeline" (str)
5. "overall_match_score" - int 0-100
6. "summary" - str, 2-3 sentences of career coach advice

Return ONLY the Python dict, no markdown, no explanation."""

    model, err = _get_configured_model()
    if model is None:
        return _mock_resume_vs_job(resume_text, job_listing)

    try:
        response = model.generate_content(prompt)
    except Exception as api_err:
        err_msg = str(api_err)
        if "API_KEY_INVALID" in err_msg or "API key not valid" in err_msg:
            return _mock_resume_vs_job(resume_text, job_listing)
        raise

    try:
        import json, re, ast
        text = response.text.strip()
        if "```" in text:
            text = re.sub(r"```\w*\n?", "", text)
        try:
            return json.loads(text)
        except json.JSONDecodeError:
            return ast.literal_eval(text)
    except Exception as e:
        print("Error parsing analyze_resume_vs_job:", e)
        return {
            "aligned_skills": [], "skills_to_highlight": [], "gaps": [], "how_to_address_gaps": [],
            "overall_match_score": 0, "summary": str(response.text)[:500] if response.text else str(e)
        }


# =====================================================
#  PHASE 2 — AI SKILL EXTRACTION
# =====================================================
def extract_skills(text: str) -> list:
    """
    Uses Gemini to extract professional skills from free text
    (resume, LinkedIn summary, experience description).
    Returns a Python list of skills.
    """

    prompt = f"""
Extract all professional skills from the following text.
Return ONLY a valid Python list of strings (no explanation, no extra text).

Text:
{text}
"""

    model = genai.GenerativeModel(MODEL_NAME)
    response = model.generate_content(prompt)

    try:
        skills = eval(response.text)
        if isinstance(skills, list):
            cleaned = sorted({s.strip() for s in skills if isinstance(s, str) and s.strip()})
            return cleaned
        return []
    except Exception as e:
        print("Error parsing extract_skills response:", e)
        return []
def project_salary(current_salary: float, risk_level: str, resilience_score: int, market_demand: str) -> dict:
    """
    Simple salary projection model for 2030.
    Inputs:
      - current_salary
      - risk_level: "High", "Medium", "Low"
      - resilience_score: 0–100
      - market_demand: "Declining", "Stable", "Growing"
    Returns:
      - current_salary
      - projected_2030
      - wage_premium_factor
      - market_demand_score
    """

    # Base growth
    growth_factor = 1.20  # +20% by 2030

    # Adjust by risk level
    if risk_level.lower().startswith("high"):
        growth_factor -= 0.10
    elif risk_level.lower().startswith("low"):
        growth_factor += 0.10

    # Adjust by resilience
    if resilience_score >= 70:
        growth_factor += 0.10
    elif resilience_score <= 40:
        growth_factor -= 0.05

    # Market demand
    if market_demand.lower() == "growing":
        market_demand_score = "High"
        growth_factor += 0.10
    elif market_demand.lower() == "declining":
        market_demand_score = "Low"
        growth_factor -= 0.10
    else:
        market_demand_score = "Medium"

    projected = round(current_salary * growth_factor, 2)

    return {
        "current_salary": current_salary,
        "projected_2030": projected,
        "wage_premium_factor": round(growth_factor, 2),
        "market_demand_score": market_demand_score,
    }


# =====================================================
#  PHASE 3 — RESUME PARSER
# =====================================================
def parse_resume(text: str) -> dict:
    """
    Extracts structured information from a resume:
      - skills
      - experience (roles + years)
      - tools
      - certifications
    Returns a Python dict.
    """

    prompt = f"""
You are a professional resume parser.

Extract the following from the text below:

1. skills → list of skills  
2. experience → list of dicts:
   - job_title
   - years (estimate if unclear)
3. tools → list of tools or technologies
4. certifications → list of certifications

Return ONLY a valid Python dict with keys:
["skills", "experience", "tools", "certifications"]

Text:
{text}
"""

    model = genai.GenerativeModel(MODEL_NAME)
    response = model.generate_content(prompt)

    try:
        data = eval(response.text)

        # Normalize skills
        data["skills"] = sorted({s.strip() for s in data.get("skills", [])})

        # Normalize tools
        data["tools"] = sorted({t.strip() for t in data.get("tools", [])})

        # Normalize certifications
        data["certifications"] = sorted({c.strip() for c in data.get("certifications", [])})

        # Clean experience
        cleaned_exp = []
        for exp in data.get("experience", []):
            if isinstance(exp, dict):
                cleaned_exp.append({
                    "job_title": exp.get("job_title", "").strip(),
                    "years": exp.get("years", "").strip()
                })
        data["experience"] = cleaned_exp

        return data

    except Exception as e:
        print("Error parsing resume:", e)
        return {
            "skills": [],
            "experience": [],
            "tools": [],
            "certifications": []
        }
    