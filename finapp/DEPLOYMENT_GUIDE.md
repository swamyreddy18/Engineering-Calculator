# 🚀 FinCalc Pro — Deployment Guide
## How to Put Your App Online So Anyone Can Access It

---

## STEP 1 — Set Up Your Project on GitHub

GitHub stores your code in the cloud. Hosting platforms pull from it.

1. Go to https://github.com and create a free account
2. Click **"New repository"** → name it `fincalc-pro` → set to **Public** → click Create
3. On your computer, open a terminal in the `finapp/` folder and run:

```bash
git init
git add .
git commit -m "Initial commit"
git branch -M main
git remote add origin https://github.com/YOUR_USERNAME/fincalc-pro.git
git push -u origin main
```

✅ Your code is now on GitHub.

---

## STEP 2 — Deploy on Railway (FREE, Recommended)

Railway is the easiest way. Free tier = 500 hours/month.

### A) Sign Up
1. Go to https://railway.app
2. Click **"Login"** → **"Login with GitHub"** → authorize Railway

### B) Deploy
1. Click **"New Project"**
2. Click **"Deploy from GitHub repo"**
3. Select your `fincalc-pro` repository
4. Railway **auto-detects** Python + the Procfile — no config needed!
5. Click **Deploy** and wait ~2 minutes

### C) Get Your Public URL
1. Once deployed, click your project
2. Go to **Settings → Domains**
3. Click **"Generate Domain"**
4. You get a free URL like: `https://fincalc-pro-production.up.railway.app`

**Share that link — anyone in the world can use your app!**

---

## ALTERNATIVE — Deploy on Render (Also Free)

1. Go to https://render.com → sign up with GitHub
2. Click **"New"** → **"Web Service"**
3. Connect your GitHub repo
4. Fill in:
   - **Build Command:** `pip install -r requirements.txt`
   - **Start Command:** `uvicorn main:app --host 0.0.0.0 --port $PORT`
5. Click **"Create Web Service"**
6. Wait ~3 minutes → get your URL like `https://fincalc-pro.onrender.com`

> ⚠️ Note: Render free tier "sleeps" after 15 min of inactivity (first request takes 30s to wake up). Railway does not have this issue.

---

## ALTERNATIVE — Deploy on Fly.io (More Control)

```bash
# Install flyctl CLI
curl -L https://fly.io/install.sh | sh

# Login
flyctl auth login

# Inside your finapp/ folder:
flyctl launch        # follow prompts, choose a region
flyctl deploy        # deploys your app
flyctl open          # opens your live URL
```

---

## ⚠️ Important Note About the Database

Your app uses SQLite (`app.db`) which stores data **on the server's disk**.

- **Railway / Render free tiers** reset the disk on each deploy, meaning history gets wiped when you redeploy.
- For permanent history, upgrade to **Railway's $5/month** plan with a persistent volume, OR switch to a free PostgreSQL database (Railway and Render both offer one free Postgres database).

To switch to Postgres later, change one line in `main.py`:
```python
# Replace this:
DATABASE_URL = "sqlite:///./app.db"

# With this (Railway gives you a DATABASE_URL env variable):
DATABASE_URL = os.environ.get("DATABASE_URL", "sqlite:///./app.db")
```

---

## Running Locally (For Testing Before Deploying)

```bash
# 1. Install Python 3.11+ from python.org if you haven't

# 2. Open terminal in your finapp/ folder

# 3. Create a virtual environment
python -m venv venv
source venv/bin/activate        # Mac/Linux
venv\Scripts\activate           # Windows

# 4. Install dependencies
pip install -r requirements.txt

# 5. Start the app
uvicorn main:app --reload

# 6. Open your browser to:
#    http://localhost:8000
```

---

## Your App's File Structure

```
finapp/
├── main.py            ← FastAPI backend + all calculation logic
├── requirements.txt   ← Python packages needed
├── Procfile           ← Tells Railway/Render how to start the app
├── runtime.txt        ← Python version
├── .gitignore         ← Files Git should ignore
└── templates/
    └── index.html     ← The full UI (glassmorphism design)
```

---

## Summary — Quickest Path to Online

| Step | Action |
|------|--------|
| 1 | Push code to GitHub |
| 2 | Sign up at railway.app with GitHub |
| 3 | Click "Deploy from GitHub repo" |
| 4 | Generate a domain |
| 5 | Share the link! 🎉 |

**Total time: ~10 minutes**
