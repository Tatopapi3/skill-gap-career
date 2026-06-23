# engine.py

from jobs_data import JOBS
from learning_paths import LEARNING_PATHS

def analyze_user(target_job, user_skills):
    required = JOBS[target_job]["skills_required"]

    skills_have = [s for s in required if s in user_skills]
    skills_missing = [s for s in required if s not in user_skills]

    match_score = int(len(skills_have) / len(required) * 100)
     
    missing_with_paths = []
    for skill in skills_missing:
        info = LEARNING_PATHS.get(skill, {})
        missing_with_paths.append({
            "skill": skill,
            "why": info.get("why", "Important for this role."),
            "start_here": info.get("start_here", "Start with basics."),
            "resource": info.get("resource", "")
        })

    return {
        "target_job": target_job,
        "skills_have": skills_have,
        "skills_missing": missing_with_paths,
        "match_score": f"{match_score}%"
    }
import datetime

CURRENT_YEAR = datetime.datetime.now().year

TRENDING_2030_SKILLS = {
    "AI",
    "Machine Learning",
    "Prompt Engineering",
    "LLMs",
    "MLOps",
    "Data Engineering",
    "Automation",
    "Cloud",
    "GenAI",
}

def apply_skill_decay(user_skills_with_years: dict) -> dict:
    """
    user_skills_with_years: { "Python": 2024, "Excel": 2018, ... }
    Returns: { "Python": weight, "Excel": weight, ... }
    """
    weights = {}
    for skill, last_used_year in user_skills_with_years.items():
        years_ago = max(0, CURRENT_YEAR - last_used_year)

        # Base weight
        weight = 1.0

        # Decay if older than 3 years
        if years_ago > 3:
            weight *= 0.6  # reduce impact

        # Mark as stale if older than 5 years
        if years_ago > 5:
            weight *= 0.4

        # Boost trending 2030 skills
        if skill in TRENDING_2030_SKILLS:
            weight *= 1.3

        weights[skill] = round(weight, 2)

    return weights
