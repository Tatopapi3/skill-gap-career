import io
import os
import streamlit as st
import pandas as pd
from dotenv import load_dotenv
from fpdf import FPDF

# Your backend logic
from logic import analyze_gaps, analyze_resume_vs_job
from jobs_data import JOBS
from learning_paths import LEARNING_PATHS
from engine import analyze_user

load_dotenv()

# -----------------------------------------------------
# PAGE CONFIG + DARK THEME
# -----------------------------------------------------
st.set_page_config(page_title="1-Year AI-Powered Career Navigator", page_icon="🧭")

# Streamlit Cloud: load API key from app Secrets (share.streamlit.io → Settings → Secrets)
try:
    _gemini = st.secrets.get("GEMINI_API_KEY", "")
    if _gemini and str(_gemini).strip() and str(_gemini) != "your-gemini-api-key-here":
        os.environ["GEMINI_API_KEY"] = str(_gemini).strip()
except (FileNotFoundError, AttributeError, KeyError, TypeError):
    pass

DARK_THEME = """
<style>
/* High visibility: strong contrast, bright text on dark bg */
:root {
    --bg-main: #1e2229;
    --bg-card: #272c36;
    --text-primary: #ffffff;
    --text-secondary: #e0e4eb;
    --border-soft: #5c6574;
    --accent-home: #e8c864;
    --accent-skillgap: #4dd9a0;
    --accent-ai: #6eb3f7;
}
body, .main, .main .block-container { 
    background-color: var(--bg-main) !important; 
    color: var(--text-primary) !important;
}
.main * { color: inherit; }
.stMarkdown p, .stMarkdown span, .stMarkdown li { color: var(--text-primary) !important; }
.main-title { font-size: 2.2rem; font-weight: 700; color: var(--text-primary) !important; }
.subtitle { color: var(--text-secondary) !important; font-size: 1rem; font-weight: 500; }
.main-title-home { color: var(--accent-home) !important; }
.main-title-ai { color: var(--accent-ai) !important; }

/* Home block - high contrast */
.block-home { background: #2a2f3a !important; border: 2px solid #6b7565; border-radius: 1rem; padding: 1.5rem; margin: 1rem 0; }
.block-home h3 { color: var(--accent-home) !important; font-weight: 700; font-size: 1.2rem; }
.block-home p, .block-home ul, .block-home li { color: var(--text-primary) !important; font-size: 1rem; line-height: 1.8; }

/* Skill-Gap block */
.block-skillgap { background: #2a2f3a !important; border: 2px solid var(--accent-skillgap); border-radius: 1rem; padding: 1.5rem; }
.block-skillgap h3 { color: var(--accent-skillgap) !important; font-weight: 700; }
.skill-card { background: #2d3340 !important; border: 2px solid var(--border-soft); border-radius: 0.75rem; padding: 1rem; margin-bottom: 0.75rem; }
.skill-card strong, .skill-card p, .skill-card span { color: var(--text-primary) !important; }
.skill-card-have { border-left: 5px solid var(--accent-skillgap); }
.skill-card-missing { border-left: 5px solid #e8987a; }

/* Labels - must be very visible */
.main label { color: var(--text-primary) !important; font-weight: 600 !important; font-size: 1rem !important; }
.main [data-baseweb="input"], .main [data-baseweb="textarea"] {
    background-color: #2d3340 !important; border: 2px solid var(--border-soft) !important; color: var(--text-primary) !important;
}
.main [data-baseweb="select"] { color: var(--text-primary) !important; }

/* Headings - bright white */
.main h1, .main h2, .main h3, .main h4 { color: var(--text-primary) !important; font-weight: 700 !important; }

/* Badges - strong contrast */
.badge-high { background: #8b3a3a; color: #fff; padding: 5px 12px; border-radius: 8px; font-weight: 600; }
.badge-medium { background: #7a5c2e; color: #fff; padding: 5px 12px; border-radius: 8px; font-weight: 600; }
.badge-low { background: #2d5c44; color: #fff; padding: 5px 12px; border-radius: 8px; font-weight: 600; }

/* Tabs & metrics */
[data-testid="stTabs"] { background: #2d3340 !important; border: 2px solid var(--border-soft); border-radius: 0.5rem; }
[data-testid="stMetric"] { background: #2d3340 !important; border: 2px solid var(--accent-ai); color: var(--text-primary) !important; font-weight: 700 !important; }
[data-testid="stTabs"] [role="tab"] { color: var(--text-primary) !important; font-weight: 600 !important; }

/* Sidebar - professional dark theme */
[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #1e293b 0%, #0f172a 100%) !important;
    border-right: 1px solid #334155 !important;
}
[data-testid="stSidebar"] * { color: #e2e8f0 !important; }
[data-testid="stSidebar"] label { color: #cbd5e1 !important; font-weight: 600 !important; }
[data-testid="stSidebar"] h1, [data-testid="stSidebar"] h2, [data-testid="stSidebar"] h3 { color: #f1f5f9 !important; }
[data-testid="stSidebar"] p, [data-testid="stSidebar"] span { color: #cbd5e1 !important; }
[data-testid="stSidebar"] input { background-color: #1e293b !important; color: #f1f5f9 !important; border: 1px solid #475569 !important; }

/* Navigation radio - professional slate palette (accessible, easy on eyes) */
[data-testid="stSidebar"] [role="radiogroup"] { padding: 0.25rem 0 !important; }
[data-testid="stSidebar"] [role="radiogroup"] label {
    color: #94a3b8 !important;
    font-weight: 500 !important;
    padding: 0.5rem 0.75rem !important;
    border-radius: 0.5rem !important;
}
[data-testid="stSidebar"] [role="radiogroup"] label:hover { color: #cbd5e1 !important; background: rgba(148, 163, 184, 0.08) !important; }
[data-testid="stSidebar"] [data-testid="stMarkdown"], [data-testid="stSidebar"] [data-testid="stMarkdown"] * { color: #cbd5e1 !important; }

/* DataFrames & generic text */
[data-testid="stDataFrame"] { color: var(--text-primary) !important; }
.stAlert, .stSuccess, .stWarning, .stInfo { color: var(--text-primary) !important; }

/* Expanders - dark background so "How to use" content is visible */
[data-testid="stExpander"] {
    background-color: #2a2f3a !important;
    border: 2px solid #5c6574 !important;
    border-radius: 0.5rem !important;
}
[data-testid="stExpander"] summary {
    background-color: #2a2f3a !important;
    color: #f1f5f9 !important;
    font-weight: 600 !important;
}
[data-testid="stExpander"] [data-testid="stExpanderDetails"],
[data-testid="stExpander"] div[style*="overflow"] {
    background-color: #2a2f3a !important;
}
[data-testid="stExpander"] * {
    color: #e0e4eb !important;
}
[data-testid="stExpander"] summary * {
    color: #f1f5f9 !important;
}
[data-testid="stExpander"] a {
    color: #6eb3f7 !important;
}
</style>
"""
st.markdown(DARK_THEME, unsafe_allow_html=True)

# -----------------------------------------------------
# GLOBAL SEARCH SUGGESTIONS
# -----------------------------------------------------
GLOBAL_SEARCH_SUGGESTIONS = [
    "AI Engineer skills",
    "Prompt Engineering career",
    "LLM and GenAI roles",
    "Machine Learning path",
    "AI agents",
    "RAG and embeddings",
    "Future-proof AI roles",
    "AI Product Manager",
    "GenAI Developer",
    "AI certifications",
]

# -----------------------------------------------------
# JOB TITLES — AI roles first
# -----------------------------------------------------
JOB_TITLES = [
    "AI Engineer",
    "AI Prompt Engineer",
    "Machine Learning Engineer",
    "GenAI Developer",
    "Data Scientist (AI)",
    "AI Product Manager",
    "AI Solutions Architect",
    "AI/ML Research Scientist",
    "AI Trainer / Fine-Tuner",
    "Data Analyst",
    "Software Engineer",
    "Cloud Engineer",
    "Product Manager",
    "UX Designer",
]

# -----------------------------------------------------
# PDF REPORT GENERATOR
# -----------------------------------------------------
def generate_pdf_report(text: str) -> bytes:
    try:
        pdf = FPDF()
        pdf.add_page()
        pdf.set_font("Helvetica", size=10)
        pdf.set_auto_page_break(auto=True, margin=20)
        pdf.set_margins(20, 20, 20)

        w = pdf.epw  # effective page width
        # new_x="LMARGIN" resets cursor to left after each cell (fixes "not enough space" error)
        for line in text.split("\n"):
            safe = "".join(c if 32 <= ord(c) < 127 else "?" for c in str(line)[:200])
            if not safe:
                safe = " "
            for i in range(0, len(safe), 60):
                chunk = safe[i : i + 60]
                if chunk.strip():
                    pdf.multi_cell(w, 5, chunk, new_x="LMARGIN")

        out = pdf.output(dest="S")
        return bytes(out) if not isinstance(out, bytes) else out
    except Exception:
        pdf = FPDF()
        pdf.add_page()
        pdf.set_font("Helvetica", size=12)
        pdf.cell(0, 10, "1-Year Career Report", ln=True)
        pdf.cell(0, 10, "View full report in the app.", ln=True)
        out = pdf.output(dest="S")
        return bytes(out) if not isinstance(out, bytes) else out

# -----------------------------------------------------
# TEXT REPORT FOR OLD AI ENGINE
# -----------------------------------------------------
def _safe_str(val):
    """Convert to PDF-safe string (max length, no dict repr)."""
    if val is None:
        return ""
    if isinstance(val, (list, tuple)):
        return ", ".join(str(x) for x in val)[:500]
    if isinstance(val, dict):
        return str(val.get("error", val))[:300]
    s = str(val).strip()[:500]
    return s.replace("\x00", "")  # Remove null bytes

def generate_report(result):
    fo = result.get("future_outlook", {}) or {}
    rc = result.get("resilience_compass", {}) or {}
    gaps = result.get("gaps", [])
    cp = result.get("career_path", {}) or {}

    text = f"""
1-Year AI-Powered Career Report

Match Score: {result.get('match_score', 'N/A')}

Role Evolution:
{_safe_str(fo.get('role_evolution'))}

Growing Roles:
{_safe_str(fo.get('growing_roles_2030') or fo.get('growing_roles'))}

Declining Roles:
{_safe_str(fo.get('declining_roles_2030') or fo.get('declining_roles'))}

AI Augmentation Score:
{_safe_str(fo.get('augmentation_score'))}

Resilience Compass:
AI Control Type: {_safe_str(rc.get('ai_control_type'))}
Risk Level: {_safe_str(rc.get('risk_level'))}
Resilience Score: {_safe_str(rc.get('resilience_score'))}
Agentic Shift: {_safe_str(rc.get('agentic_shift'))}
Agent Recommendations: {_safe_str(rc.get('agent_recommendations'))}
Wage Premium Factor: {_safe_str(rc.get('wage_premium_factor'))}
Salary Projection: {_safe_str(rc.get('salary_projection_2030') or rc.get('salary_projection'))}

Career Path (1 Year):
Q1: {_safe_str(cp.get('Q1') or cp.get('2026'))}
Q2: {_safe_str(cp.get('Q2') or cp.get('2027'))}
Q3: {_safe_str(cp.get('Q3') or cp.get('2028'))}
Q4: {_safe_str(cp.get('Q4') or cp.get('2029'))}

Skill Gaps:
"""

    for gap in (gaps or []):
        if isinstance(gap, dict):
            text += f"""
Skill: {_safe_str(gap.get('skill'))}
Why it matters: {_safe_str(gap.get('why_it_matters') or gap.get('why_it_matters_2026'))}
AI Level: {_safe_str(gap.get('ai_experience_level'))}
Tier: {_safe_str(gap.get('skill_tier'))}
Salary Impact: {_safe_str(gap.get('salary_impact'))}
Certification: {_safe_str(gap.get('certification'))}
"""
    return text

# -----------------------------------------------------
# RESUME TEXT EXTRACTION
# -----------------------------------------------------
def extract_text_from_file(uploaded_file) -> str:
    """Extract text from PDF, DOCX, or TXT."""
    if uploaded_file is None:
        return ""
    name = uploaded_file.name.lower()
    content = uploaded_file.read()
    try:
        if name.endswith(".pdf"):
            try:
                from pypdf import PdfReader
                reader = PdfReader(io.BytesIO(content))
                return "\n".join(p.extract_text() or "" for p in reader.pages)
            except ImportError:
                return "[Install pypdf: pip install pypdf]"
        if name.endswith(".docx"):
            try:
                from docx import Document
                doc = Document(io.BytesIO(content))
                return "\n".join(p.text for p in doc.paragraphs)
            except ImportError:
                return "[Install python-docx: pip install python-docx]"
        if name.endswith(".txt"):
            return content.decode("utf-8", errors="replace")
    except Exception as e:
        return f"[Error: {e}]"
    return ""


# -----------------------------------------------------
# SIDEBAR API CONFIG
# -----------------------------------------------------
def ensure_api_key_from_sidebar():
    with st.sidebar:
        st.header("🔐 Optional: API Key")
        st.caption("App works without a key. Add one for full AI analysis.")
        gemini_key = st.text_input("Gemini API Key (optional)", type="password", placeholder="Paste key for AI features", help="Get free key at aistudio.google.com/app/apikey")
        if gemini_key:
            os.environ["GEMINI_API_KEY"] = gemini_key
            st.success("AI analysis enabled.")

# -----------------------------------------------------
# SKILL-GAP ANALYZER PAGE
# -----------------------------------------------------
def skill_gap_page():
    st.markdown("""
    <div style="background: linear-gradient(135deg, #064e3b 0%, #065f46 100%); border: 2px solid #34d399; 
        border-radius: 1rem; padding: 1.5rem; margin-bottom: 1.5rem;">
    <h1 style="color: #34d399; font-weight: 700; margin: 0 0 0.5rem 0;">🧭 Skill-Gap Career Navigator</h1>
    <p style="color: #a7f3d0; margin: 0; font-size: 1rem;">Compare your skills to your target role. See what you have and what to build.</p>
    </div>
    """, unsafe_allow_html=True)

    with st.expander("💡 How to use", expanded=False):
        st.markdown("""
        1. **Pick a target role** from the dropdown (e.g. AI Engineer, Prompt Engineer).  
        2. **List your current skills** — one per line or separated by commas (e.g. `Python, Git, Excel`).  
        3. Click **Analyze my skill gaps** to see your match score, what you already have, and what to learn next with links to resources.
        """)

    job_titles = list(JOBS.keys())
    target_job = st.selectbox(
        "Choose your target role:",
        job_titles,
        key="sg_target",
        help="Select the job you want to work toward."
    )

    skills_input = st.text_area(
        "Enter your current skills:",
        placeholder="e.g. Python, HTML, CSS, Git, Excel, communication",
        key="sg_skills",
        height=120,
        help="Separate skills with commas or new lines. We'll match them to the role."
    )

    col_btn, col_sample = st.columns([1, 2])
    with col_btn:
        analyze_clicked = st.button("Analyze my skill gaps", type="primary", key="sg_btn")
    with col_sample:
        if st.button("Try with sample skills", key="sg_sample"):
            st.session_state["sg_skills"] = "Python, Git, Excel, communication"
            st.rerun()

    if analyze_clicked:
        user_skills = [s.strip() for s in (skills_input or "").replace("\n", ",").split(",") if s.strip()]

        if not user_skills:
            st.warning("Please enter at least one skill, or click **Try with sample skills** to see how it works.")
            return

        result = analyze_user(target_job, user_skills)

        st.markdown(f"""
        <div class="block-skillgap">
        <h3 style="color: var(--accent-skillgap);">Match score for {target_job}: {result['match_score']}</h3>
        </div>
        """, unsafe_allow_html=True)

        st.markdown('<h4 style="color: var(--accent-skillgap); margin-top: 1.5rem;">✅ Skills you already have</h4>', unsafe_allow_html=True)
        skills_have_text = ", ".join(result["skills_have"]) if result["skills_have"] else "None yet — great place to start."
        st.markdown(f'<div class="skill-card skill-card-have"><p style="color: #ffffff; margin: 0; font-size: 1rem;">{skills_have_text}</p></div>', unsafe_allow_html=True)

        st.markdown('<h4 style="color: #e8987a; margin-top: 1.5rem; font-weight: 700;">📚 Skills you need to build</h4>', unsafe_allow_html=True)
        for item in result["skills_missing"]:
            resource_link = f'<a href="{item["resource"]}" target="_blank" style="color: var(--accent-skillgap);">Suggested resource</a>' if item.get("resource") else ""
            st.markdown(f"""
            <div class="skill-card skill-card-missing">
            <p style="margin: 0 0 0.5rem 0;"><strong style="color: var(--text-primary);">{item['skill']}</strong></p>
            <p style="color: #e0e4eb; margin: 0 0 0.5rem 0; font-size: 1rem;">{item["why"]}</p>
            {f'<p style="margin: 0;">{resource_link}</p>' if resource_link else ''}
            </div>
            """, unsafe_allow_html=True)


# -----------------------------------------------------
# RESUME VS JOB LISTING — CAREER COACH
# -----------------------------------------------------
def resume_vs_job_page():
    st.markdown("""
    <div style="background: linear-gradient(135deg, #312e81 0%, #4c1d95 100%); border: 2px solid #a78bfa; 
        border-radius: 1rem; padding: 1.5rem; margin-bottom: 1.5rem;">
    <h1 style="color: #a78bfa; font-weight: 700; margin: 0 0 0.5rem 0;">📄 Resume vs Job Listing</h1>
    <p style="color: #e9d5ff; margin: 0; font-size: 1rem;">Upload your resume and paste a job listing. Get expert career coach feedback.</p>
    </div>
    """, unsafe_allow_html=True)

    with st.expander("💡 How to use", expanded=False):
        st.markdown("""
        - **Resume:** Upload a PDF/DOCX/TXT file, or paste your resume text in the box.  
        - **Job listing:** Paste the full job description (requirements, responsibilities).  
        - Click **Get Career Coach Analysis** to see how you match, what to highlight, and what gaps to fix.
        """)

    col1, col2 = st.columns([1, 1])
    with col1:
        st.markdown("#### 📎 Your Resume")
        resume_file = st.file_uploader("Upload PDF, DOCX, or TXT", type=["pdf", "docx", "txt"], key="resume_upload", help="Upload your resume file, or use the text box below.")
        resume_paste = st.text_area("Or paste resume text here", height=120, placeholder="Paste your resume content (experience, skills, education)...", key="resume_paste")
    with col2:
        st.markdown("#### 📋 Job Listing")
        job_listing = st.text_area("Paste the job description", height=200, placeholder="Paste the full job post: requirements, responsibilities, skills...", key="job_listing", help="Copy from the job ad for best results.")

    if st.button("🎯 Get Career Coach Analysis", type="primary"):
        resume_text = extract_text_from_file(resume_file) if resume_file else ""
        if resume_paste.strip():
            resume_text = (resume_text + "\n\n" + resume_paste).strip() if resume_text else resume_paste

        if not resume_text.strip():
            st.warning("Please upload a resume file or paste your resume text in the left column.")
            return
        if not job_listing.strip():
            st.warning("Please paste the job description in the right column.")
            return

        with st.spinner("Your career coach is analyzing..."):
            result = analyze_resume_vs_job(resume_text, job_listing)

        summary = result.get("summary", "")

        score = result.get("overall_match_score", 0)
        st.success(f"**Overall Match Score: {score}/100**")
        if summary:
            st.info(summary)

        tab1, tab2, tab3, tab4 = st.tabs(["✅ Aligned Skills", "💡 Highlight More", "⚠️ Gaps", "📋 How to Address Gaps"])
        with tab1:
            for item in result.get("aligned_skills", []):
                if isinstance(item, dict):
                    st.markdown(f"**{item.get('skill', '—')}** - {item.get('evidence', '')} | Relevance: {item.get('relevance', '')}")
                else:
                    st.write(item)
            if not result.get("aligned_skills"):
                st.write("No aligned skills found.")
        with tab2:
            for item in result.get("skills_to_highlight", []):
                if isinstance(item, dict):
                    st.markdown(f"**{item.get('skill', '—')}** | Suggestion: {item.get('suggestion', '')}")
                else:
                    st.write(item)
            if not result.get("skills_to_highlight"):
                st.write("No suggestions.")
        with tab3:
            for item in result.get("gaps", []):
                if isinstance(item, dict):
                    st.markdown(f"**{item.get('skill', '—')}** ({item.get('importance', '')}) - {item.get('why_needed', '')}")
                else:
                    st.write(item)
            if not result.get("gaps"):
                st.write("No gaps identified.")
        with tab4:
            for item in result.get("how_to_address_gaps", []):
                if isinstance(item, dict):
                    st.markdown(f"**{item.get('skill', '—')}** ({item.get('timeline', '')}) - Action: {item.get('action', '')} | Resource: {item.get('resource', '')}")
                else:
                    st.write(item)
            if not result.get("how_to_address_gaps"):
                st.write("No action plan.")


# -----------------------------------------------------
# AI SKILLS & ROLES PAGE
# -----------------------------------------------------
AI_ROLES = [
    ("AI Engineer", "Build and deploy AI systems. Python, ML, LLMs, Prompt Engineering."),
    ("AI Prompt Engineer", "Design prompts for ChatGPT, Claude, Gemini. Critical for AI products."),
    ("Machine Learning Engineer", "ML models in production. Python, scikit-learn, PyTorch, MLOps."),
    ("GenAI Developer", "Build apps with LLMs. RAG, embeddings, LangChain, API integration."),
    ("Data Scientist (AI)", "Data + ML + LLMs. Statistics, Python, experiment design."),
    ("AI Product Manager", "Lead AI products. Roadmapping, ethics, user research, AI literacy."),
    ("AI Solutions Architect", "Design AI systems. Cloud, ML pipelines, security, APIs."),
]
AI_SKILLS_INFO = [
    ("Prompt Engineering", "Craft effective prompts for LLMs. Chain-of-thought, few-shot, role-based."),
    ("LLMs", "Understand transformers, context windows, fine-tuning, and deployment."),
    ("Machine Learning", "Supervised/unsupervised learning, model evaluation, scikit-learn."),
    ("RAG", "Retrieval-Augmented Generation. Embeddings, vector DBs, retrieval pipelines."),
    ("Python", "Core language for AI. NumPy, pandas, and ML libraries."),
    ("PyTorch / TensorFlow", "Deep learning frameworks for building neural networks."),
    ("MLOps", "Deploy and maintain ML models. CI/CD, monitoring, model versioning."),
]

def ai_skills_page():
    st.markdown("""
    <div style="background: linear-gradient(135deg, #0c4a6e 0%, #075985 100%); border: 2px solid #38bdf8; 
        border-radius: 1rem; padding: 1.5rem; margin-bottom: 1.5rem;">
    <h1 style="color: #38bdf8; font-weight: 700; margin: 0 0 0.5rem 0;">🤖 AI Skills & Roles</h1>
    <p style="color: #bae6fd; margin: 0; font-size: 1rem;">Information and resources to build AI skills and land AI-focused roles.</p>
    </div>
    """, unsafe_allow_html=True)

    with st.expander("💡 How to use", expanded=False):
        st.markdown("Use the tabs: **No Experience? Start Here** for a step-by-step path, **AI Roles** and **AI Skills** for role/skill details, **Learning Resources** for quick links. Then try **Skill-Gap Navigator** to compare your skills to a role.")

    tab_zero, tab_roles, tab_skills, tab_resources = st.tabs(["🚀 No Experience? Start Here", "📋 AI Roles", "🛠 AI Skills", "📚 Learning Resources"])

    with tab_zero:
        st.markdown("### No prior experience? Here's how to build AI skills from zero")
        st.markdown("""
        **You can use AI to learn AI** — no degree or background required. Follow this path:
        """)
        st.markdown("""
        <div class="skill-card" style="border-left: 5px solid var(--accent-skillgap);">
        <strong>Step 1: Use AI as your tutor (Week 1–2)</strong><br>
        Use ChatGPT, Claude, or Gemini. Ask: "Explain Python like I'm 10" or "Help me write a simple script."
        Build by doing — AI writes code with you, you learn by editing and asking questions.
        <br><a href="https://chat.openai.com" target="_blank" style="color: var(--accent-ai);">ChatGPT</a> • 
        <a href="https://claude.ai" target="_blank" style="color: var(--accent-ai);">Claude</a> • 
        <a href="https://gemini.google.com" target="_blank" style="color: var(--accent-ai);">Gemini</a>
        </div>
        """, unsafe_allow_html=True)
        st.markdown("""
        <div class="skill-card" style="border-left: 5px solid var(--accent-skillgap);">
        <strong>Step 2: Prompt Engineering — no code needed (Week 2–4)</strong><br>
        Learn to write good prompts. Free, fast, and opens doors to AI roles.
        <br><a href="https://learnprompting.org" target="_blank" style="color: var(--accent-ai);">learnprompting.org</a> • 
        <a href="https://www.promptingguide.ai" target="_blank" style="color: var(--accent-ai);">promptingguide.ai</a>
        </div>
        """, unsafe_allow_html=True)
        st.markdown("""
        <div class="skill-card" style="border-left: 5px solid var(--accent-skillgap);">
        <strong>Step 3: Python basics (Month 1–2)</strong><br>
        Start with free interactive courses. Use AI to explain errors and suggest fixes.
        <br><a href="https://www.learnpython.org" target="_blank" style="color: var(--accent-ai);">learnpython.org</a> • 
        <a href="https://www.codecademy.com/learn/learn-python-3" target="_blank" style="color: var(--accent-ai);">Codecademy Python</a>
        </div>
        """, unsafe_allow_html=True)
        st.markdown("""
        <div class="skill-card" style="border-left: 5px solid var(--accent-skillgap);">
        <strong>Step 4: Build your first AI project (Month 2–3)</strong><br>
        Use OpenAI or Google AI APIs. Build a chatbot, summarizer, or simple app. Copy-paste examples, then modify. AI helps you debug.
        <br><a href="https://platform.openai.com/docs/quickstart" target="_blank" style="color: var(--accent-ai);">OpenAI Quickstart</a> • 
        <a href="https://ai.google.dev" target="_blank" style="color: var(--accent-ai);">Google AI for Developers</a>
        </div>
        """, unsafe_allow_html=True)
        st.markdown("""
        <div class="skill-card" style="border-left: 5px solid var(--accent-skillgap);">
        <strong>Step 5: Target your first role (Month 3–6)</strong><br>
        AI Prompt Engineer and AI Product Manager are more accessible for beginners. Use <strong>Skill-Gap Navigator</strong> to see exactly what to learn.
        </div>
        """, unsafe_allow_html=True)
        st.info("💡 **Tip:** Use this app's Skill-Gap Navigator, pick 'AI Prompt Engineer' or 'AI Product Manager', and get a personalized list of skills + resources. Build one skill at a time.")

    with tab_roles:
        st.markdown("### AI-Focused Roles")
        st.markdown("Roles where AI skills are central. Use **Skill-Gap Navigator** to compare your skills to these.")
        for role, desc in AI_ROLES:
            st.markdown(f"""
            <div class="skill-card" style="border-left: 4px solid var(--accent-ai);">
            <strong style="color: var(--text-primary);">{role}</strong><br>
            <span style="color: #e0e4eb; font-size: 1rem;">{desc}</span>
            </div>
            """, unsafe_allow_html=True)

    with tab_skills:
        st.markdown("### Core AI Skills")
        st.markdown("Build these skills to become more AI-ready. Each has learning resources in **Skill-Gap Navigator**.")
        for skill, desc in AI_SKILLS_INFO:
            info = LEARNING_PATHS.get(skill, {}) or LEARNING_PATHS.get(skill.split(" / ")[0], {})
            resource = info.get("resource", "")
            res_link = f'<a href="{resource}" target="_blank" style="color: var(--accent-ai);">Learn →</a>' if resource else ""
            st.markdown(f"""
            <div class="skill-card">
            <strong style="color: var(--text-primary);">{skill}</strong><br>
            <span style="color: #e0e4eb; font-size: 1rem;">{desc}</span>
            {f'<br>{res_link}' if res_link else ''}
            </div>
            """, unsafe_allow_html=True)

    with tab_resources:
        st.markdown("### Quick Links")
        st.markdown("""
        - **Prompt Engineering**: [promptingguide.ai](https://www.promptingguide.ai/) | [learnprompting.org](https://learnprompting.org/)
        - **LLMs & NLP**: [Hugging Face NLP Course](https://huggingface.co/learn/nlp-course)
        - **Machine Learning**: [Coursera ML](https://www.coursera.org/learn/machine-learning) | [deeplearning.ai](https://www.deeplearning.ai/)
        - **PyTorch**: [pytorch.org/tutorials](https://pytorch.org/tutorials/)
        - **RAG & Embeddings**: [Pinecone RAG guide](https://www.pinecone.io/learn/retrieval-augmented-generation/)
        - **AI APIs**: [OpenAI](https://platform.openai.com/docs) | [Google AI](https://ai.google.dev/)
        """)
        st.info("💡 Use **Skill-Gap Navigator** to choose a target role and get personalized skill gaps + resources.")


# -----------------------------------------------------
# MAIN APP
# -----------------------------------------------------
def main():
    ensure_api_key_from_sidebar()

    if "search_history" not in st.session_state:
        st.session_state.search_history = []

    st.sidebar.markdown("---")
    with st.sidebar.expander("📖 Quick start"):
        st.markdown("""
        **New here?**
        - **Skill-Gap Navigator** — Enter your skills + target role → see gaps & resources.
        - **Resume vs Job** — Paste resume + job ad → get match feedback.
        - **AI 1-Year Navigator** — Get a full 12‑month roadmap + PDF report.
        """)

    page = st.sidebar.radio("Navigate", ["🏠 Home", "🤖 AI Skills & Roles", "🧭 Skill-Gap Navigator", "📄 Resume vs Job", "🤖 AI 1-Year Navigator"])

    # HOME PAGE
    if page == "🏠 Home":
        st.markdown("""
        <div style="background: linear-gradient(135deg, #422006 0%, #78350f 100%); border: 2px solid #fbbf24; 
            border-radius: 1rem; padding: 1.5rem; margin-bottom: 1.5rem;">
        <h1 style="color: #fbbf24; font-weight: 700; margin: 0 0 0.5rem 0;">🏠 1-Year AI-Powered Career Navigator</h1>
        <p style="color: #fef3c7; margin: 0; font-size: 1rem;">Your AI career coach for the next 12 months. Close skill gaps, land your dream role.</p>
        </div>
        """, unsafe_allow_html=True)

        st.markdown("""
        <div class="block-home">
        <h3>Why this matters</h3>
        <p style="color: #ffffff; margin-bottom: 1rem;">AI is changing jobs faster than most people can track. This tool helps you:</p>
        <ul style="color: #ffffff; line-height: 1.8;">
        <li>Find your skill gaps and close them</li>
        <li>Compare your resume to any job listing</li>
        <li>Build AI skills — Prompt Engineering, LLMs, ML, GenAI</li>
        <li>Get a 1-year career path with quarterly milestones</li>
        <li>Explore AI roles: AI Engineer, Prompt Engineer, GenAI Developer</li>
        </ul>
        </div>
        <div class="block-home">
        <h3>Top AI Skills to Learn</h3>
        <p style="color: #ffffff;">Prompt Engineering • LLMs • Machine Learning • Python • RAG • MLOps • PyTorch</p>
        <p style="color: #e0e4eb; margin-top: 0.5rem; font-size: 0.95rem;">Go to <strong>AI Skills & Roles</strong> for detailed info and learning resources.</p>
        </div>
        <div class="block-home" style="border-left: 5px solid var(--accent-skillgap);">
        <h3>No prior experience?</h3>
        <p style="color: #ffffff;">You can start from zero. Go to <strong>AI Skills & Roles</strong> → <strong>No Experience? Start Here</strong> for a step-by-step path: use AI to learn, start with Prompt Engineering (no code), then Python, then build your first project.</p>
        </div>
        """, unsafe_allow_html=True)

        st.markdown("---")
        st.markdown("### 🚀 Get started")
        st.markdown("Choose a page from the **sidebar** → **Skill-Gap Navigator** to see your gaps for a target role, or **Resume vs Job** to compare your resume to a job listing.")

        return

    if page == "🤖 AI Skills & Roles":
        ai_skills_page()
        return

    if page == "🧭 Skill-Gap Navigator":
        skill_gap_page()
        return

    if page == "📄 Resume vs Job":
        resume_vs_job_page()
        return

    # AI 1-YEAR ENGINE PAGE
    if page == "🤖 AI 1-Year Navigator":
        st.markdown("""
        <div style="background: linear-gradient(135deg, #831843 0%, #9d174d 100%); border: 2px solid #f472b6; 
            border-radius: 1rem; padding: 1.5rem; margin-bottom: 1.5rem;">
        <h1 style="color: #f472b6; font-weight: 700; margin: 0 0 0.5rem 0;">🤖 AI‑Powered 1-Year Career Navigator</h1>
        <p style="color: #fbcfe8; margin: 0; font-size: 1rem;">Your personalized 12‑month roadmap to close skill gaps and reach your target role.</p>
        </div>
        """, unsafe_allow_html=True)

        with st.expander("💡 How to use", expanded=False):
            st.markdown("""
            1. **Current skills:** List what you know (comma-separated or one per line).  
            2. **Target role:** Pick from the list or type your own (e.g. AI Engineer, Product Manager).  
            3. Click **Generate 1-Year Roadmap** to get a match score, skill gaps, and a quarterly career path.  
            You can also use **Global Search** for quick ideas.
            """)

        col1, col2 = st.columns([2, 1])
        with col1:
            global_search = st.text_input("🔎 Global Search", key="global_search_input", placeholder="e.g. AI Engineer skills, Prompt Engineering")
        with col2:
            selected_query = st.selectbox("Suggestions", ["(Select)"] + GLOBAL_SEARCH_SUGGESTIONS, help="Click to fill the search box.")
        if selected_query != "(Select)":
            global_search = selected_query

        if global_search and global_search not in st.session_state.search_history:
            st.session_state.search_history.append(global_search)

        st.sidebar.markdown("---")
        st.sidebar.subheader("🔍 Search History")
        for i, item in enumerate(st.session_state.search_history[-10:][::-1]):
            if st.sidebar.button(item, key=f"sh_{i}"):
                st.session_state.global_search_input = item

        current_skills = st.text_area(
            "Your current skills:",
            height=120,
            placeholder="e.g. Python, Excel, communication, project management",
            key="roadmap_skills",
            help="List skills you have — commas or new lines."
        )
        target_role_choice = st.selectbox("Target role", JOB_TITLES, index=None, help="Choose a role to build a roadmap toward.")
        custom_role = st.text_input("Or type a custom role", placeholder="e.g. AI Product Manager", key="roadmap_custom_role")
        target_role = target_role_choice or custom_role

        generate = st.button("🚀 Generate 1-Year Roadmap")

        if generate:
            if not (current_skills or "").strip():
                st.warning("Please enter at least one current skill.")
            elif not (target_role or "").strip():
                st.warning("Please choose or type a target role.")
            else:
                with st.spinner("Building your 1-year career plan..."):
                    result = analyze_gaps(current_skills, target_role)

                tab_overview, tab_outlook, tab_resilience, tab_gaps, tab_pivot, tab_path = st.tabs(
                    ["📊 Overview", "🌍 1-Year Outlook", "🧭 Resilience Compass", "🧩 Skill Gaps", "📌 Career Pivot", "🛣 Career Path"]
                )

                with tab_overview:
                    st.subheader("Match Overview")
                    st.metric("Match Score", f"{result.get('match_score')} / 100")

                    report_text = generate_report(result)
                    pdf_bytes = generate_pdf_report(report_text)

                    st.download_button(
                        "📄 Download 1-Year Career Report (PDF)",
                        data=pdf_bytes,
                        file_name="career_report_1yr.pdf",
                        mime="application/pdf"
                    )

                with tab_outlook:
                    st.subheader("1-Year Outlook")
                    st.write(result["future_outlook"])

                with tab_resilience:
                    st.subheader("The Resilience Compass")
                    st.write(result["resilience_compass"])

                with tab_gaps:
                    st.subheader("Top Skill Gaps")
                    for gap in result["gaps"]:
                        st.markdown('<div class="skill-card">', unsafe_allow_html=True)
                        st.write(gap)
                        st.markdown('</div>', unsafe_allow_html=True)

                with tab_pivot:
                    st.subheader("📌 Career Pivot Table")
                    pivot_data = pd.DataFrame([
                        {"Role in 2024": "Customer Support", "AI Risk": "High", "2030 Role": "AI Experience Designer"},
                        {"Role in 2024": "Data Analyst", "AI Risk": "Medium", "2030 Role": "Context Engineer"},
                        {"Role in 2024": "Project Manager", "AI Risk": "Low", "2030 Role": "AI Workflow Lead"},
                    ])
                    st.dataframe(pivot_data)

                with tab_path:
                    st.subheader("Your AI‑Generated Career Path")
                    st.write(result["career_path"])

if __name__ == "__main__":
    main()
