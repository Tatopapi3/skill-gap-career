# 1-Year AI-Powered Career Navigator

A Streamlit web app that helps users compare their skills to target job roles, identify skill gaps, get learning resources, and build a 1-year career roadmap.

## Features

- **Skill-Gap Navigator** — Match your skills to a target role
- **Resume vs Job** — Compare resume to a job listing
- **AI Skills & Roles** — Explore AI careers and learning paths
- **AI 1-Year Navigator** — Generate a quarterly career roadmap + PDF report

Works **without an API key** (placeholder analysis). Add a Gemini key for full AI-powered insights.

## Run locally

```bash
# 1. Clone and enter the project
cd skill-gap-career

# 2. Create a virtual environment (recommended)
python -m venv venv
source venv/bin/activate   # Windows: venv\Scripts\activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. (Optional) Add your API key
cp .env.example .env
# Edit .env and set GEMINI_API_KEY

# 5. Start the app
streamlit run app.py
```

Open **http://localhost:8501** in your browser.

## Deploy online (Streamlit Community Cloud)

### 1. Push to GitHub

```bash
git init
git add .
git commit -m "Initial commit: Skill-Gap Career Navigator"
git branch -M main
git remote add origin https://github.com/YOUR_USERNAME/skill-gap-career.git
git push -u origin main
```

> **Do not commit `.env`** — it is listed in `.gitignore`.

### 2. Deploy on Streamlit Cloud

1. Go to [share.streamlit.io](https://share.streamlit.io) and sign in with GitHub
2. Click **New app**
3. Select your repo, branch `main`, main file **`app.py`**
4. (Optional) Open **Advanced settings → Secrets** and add:

```toml
GEMINI_API_KEY = "your-actual-gemini-api-key"
```

5. Click **Deploy**

Your app will be live at: `https://YOUR-APP-NAME.streamlit.app`

## Deploy on Render

### 1. Push to GitHub

Same as above — your code must be on GitHub (`.env` is not committed).

### 2. Deploy on Render

**Option A — Blueprint (easiest)**

1. Go to [dashboard.render.com](https://dashboard.render.com) and sign in with GitHub
2. Click **New +** → **Blueprint**
3. Connect your `skill-gap-career` repo
4. Render reads `render.yaml` automatically
5. (Optional) Add **GEMINI_API_KEY** under Environment when prompted
6. Click **Apply**

**Option B — Manual Web Service**

1. Go to [dashboard.render.com](https://dashboard.render.com) → **New +** → **Web Service**
2. Connect your GitHub repo
3. Use these settings:

| Setting | Value |
|---------|--------|
| **Name** | `skill-gap-career` |
| **Runtime** | Python 3 |
| **Build Command** | `pip install -r requirements.txt` |
| **Start Command** | `streamlit run app.py --server.port=$PORT --server.address=0.0.0.0 --server.headless=true` |
| **Plan** | Free |

4. Under **Environment**, add (optional):
   - `GEMINI_API_KEY` = your Gemini API key
5. Click **Create Web Service**

Your app will be live at: `https://skill-gap-career.onrender.com` (or your chosen name).

> **Note:** Free tier may sleep after ~15 min of no traffic; first load can take 30–60 seconds to wake up.

## Project structure

```
skill-gap-career/
├── app.py              # Main Streamlit UI
├── logic.py            # AI / Gemini analysis
├── engine.py           # Skill-gap matching engine
├── jobs_data.py        # Job role requirements
├── learning_paths.py   # Learning resources per skill
├── requirements.txt
├── render.yaml         # Render deploy config
├── .streamlit/config.toml
├── .env.example
└── README.md
```

## API key

- **Local:** `.env` file or sidebar input
- **Streamlit Cloud:** **Secrets** in app settings
- **Render:** **Environment** variable `GEMINI_API_KEY` in the dashboard
- Users can also paste a key in the sidebar anytime

Get a free Gemini key: [aistudio.google.com/app/apikey](https://aistudio.google.com/app/apikey)

## License

MIT — use freely for learning and portfolio projects.
