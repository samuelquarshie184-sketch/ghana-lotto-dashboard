# 🚀 DEPLOY ON RENDER.COM (FREE)
## Complete Beginner's Step-by-Step Guide

**Render Free Tier:**
- ✅ 512 MB RAM
- ✅ 0.5 CPU
- ✅ Automatic HTTPS
- ✅ Deploy from GitHub
- ⚠️ Spins down after 15 min idle (wakes up in ~30 sec)

---

## 📋 WHAT YOU'LL NEED

- [ ] GitHub account (free)
- [ ] Render account (free)
- [ ] 20 minutes

---

## 🔧 STEP 1: CREATE GITHUB REPOSITORY

### 1.1 — Create GitHub Account (if you don't have one)

1. Go to: **https://github.com**
2. Click **"Sign up"**
3. Fill in: username, email, password
4. Verify your email

### 1.2 — Create a New Repository

1. Click the **"+"** icon (top-right) → **"New repository"**
2. Repository name: `ghana-lotto-dashboard`
3. Description: `Ghana Lotto Historical Analytics Dashboard`
4. Select **"Public"**
5. ✅ Check **"Add a README file"**
6. Click **"Create repository"**

---

## 📂 STEP 2: UPLOAD YOUR PROJECT TO GITHUB

### Option A: Using GitHub Web Interface (Easiest!)

1. Go to your new repository on GitHub
2. Click **"Add file"** → **"Upload files"**
3. **Drag and drop** all your project files/folders
4. Wait for upload to complete
5. Click **"Commit changes"**

### Option B: Using Git (if you have it installed)

```bash
cd ghana-lotto-dashboard
git init
git add .
git commit -m "Initial deployment"
git branch -M main
git remote add origin https://github.com/YOUR_USERNAME/ghana-lotto-dashboard.git
git push -u origin main
```

---

## ⚙️ STEP 3: CONFIGURE FOR RENDER

### 3.1 — Create Render Configuration File

Create a file called **`render.yaml`** in your project root:

```yaml
services:
  - type: web
    name: ghana-lotto-analytics
    env: python
    buildCommand: pip install -r requirements.txt
    startCommand: gunicorn --bind 0.0.0.0:$PORT app:app
    envVars:
      - key: FLASK_ENV
        value: production
      - key: FLASK_SECRET_KEY
        generateValue: true
```

### 3.2 — Update requirements.txt

Make sure these are in your `requirements.txt`:

```
Flask==3.0.0
Flask-CORS==4.0.0
requests==2.31.0
beautifulsoup4==4.12.2
lxml==4.9.3
pandas==2.1.4
openpyxl==3.1.2
reportlab==4.0.8
numpy==1.26.2
gunicorn==21.2.0
Pillow==10.1.0
```

### 3.3 — Add a `wsgi.py` File

Create a file called **`wsgi.py`** in your project root:

```python
"""
WSGI entry point for Render deployment
"""
from app import app

if __name__ == "__main__":
    app.run()
```

### 3.4 — Commit Changes to GitHub

Upload the new files (`render.yaml` and `wsgi.py`) to GitHub:

1. Go to your repository
2. Click **"Add file"** → **"Upload files"**
3. Upload `render.yaml` and `wsgi.py`
4. Click **"Commit changes"**

---

## 🌐 STEP 4: CREATE RENDER ACCOUNT

### 4.1 — Sign Up

1. Go to: **https://render.com**
2. Click **"Get Started"**
3. Choose **"GitHub"** (easiest — links your GitHub account)
4. Authorize Render to access your GitHub repos
5. Fill in your name
6. Click **"Create Account"**

### 4.2 — Create a New Web Service

1. Click **"+ New"** (top-right) → **"Web Service"**
2. Connect to your GitHub account (if not already connected)
3. Find and select: **`ghana-lotto-dashboard`**
4. Click **"Connect"**

---

## ⚙️ STEP 5: CONFIGURE THE SERVICE

### 5.1 — Service Settings

On the configuration page, fill in:

| Field | Value |
|-------|-------|
| **Name** | `ghana-lotto-analytics` |
| **Region** | Frankfurt (closest to Ghana) |
| **Branch** | `main` |
| **Root Directory** | *(leave blank)* |
| **Runtime** | `Python 3` |

### 5.2 — Build & Start Commands

| Field | Value |
|-------|-------|
| **Build Command** | `pip install -r requirements.txt` |
| **Start Command** | `gunicorn --bind 0.0.0.0:$PORT wsgi:app` |

### 5.3 — Instance Type

Select: **"Free"** (0.5 CPU, 512 MB RAM)

### 5.4 — Environment Variables

Add these:

| Key | Value |
|-----|-------|
| `FLASK_ENV` | `production` |
| `FLASK_SECRET_KEY` | *(click "Generate" to auto-create)* |
| `PYTHON_VERSION` | `3.11.0` |

### 5.5 — Deploy!

Scroll down and click **"Create Web Service"**

---

## ⏳ STEP 6: WAIT FOR DEPLOYMENT

- Render will build your app (2-5 minutes)
- Watch the logs in real-time
- You'll see: `pip install` → `gunicorn starting` → **"Live"**

---

## ✅ STEP 7: YOUR DASHBOARD IS LIVE!

Once deployment completes, you'll see:
- ✅ **"Live"** status (green)
- A URL like: `https://ghana-lotto-analytics.onrender.com`

**Click the URL** — your dashboard is now live! 

---

## 🔧 POST-DEPLOYMENT SETUP

### Initialize Database

The database will be empty on first deploy. To add sample data:

1. Go to your Render dashboard
2. Click on your service
3. Click **"Shell"** tab
4. Run:
```bash
python database.py
python scraper.py
```

### Set Up Telegram Bot (Optional)

1. Create a bot with @BotFather on Telegram
2. Get the bot token
3. In Render dashboard → **"Environment"** tab
4. Add:
   - Key: `TELEGRAM_BOT_TOKEN`
   - Value: `your-bot-token-here`
5. Click **"Save Changes"**

---

## ️ IMPORTANT NOTES

### Free Tier Limitations

- **Spins down after 15 minutes** of inactivity
- **Wakes up in ~30 seconds** when accessed
- **512 MB RAM** (enough for our app)
- **No background processes** (Telegram bot won't run automatically)

### Keeping It Alive

To prevent spin-down, use a free uptime monitor:

1. Go to: **https://uptimerobot.com** (free)
2. Sign up
3. Add your Render URL
4. Set to ping every 5 minutes

This keeps your app awake!

---

## 🔧 TROUBLESHOOTING

### "Build Failed"

Check the build logs:
- Missing dependencies? Add them to `requirements.txt`
- Python version issue? Set `PYTHON_VERSION=3.11.0` in env vars

### "Application Error"

Check the runtime logs:
- Database not initialized? Run `python database.py` and `python scraper.py` in Shell
- Port issue? Make sure start command uses `$PORT`

### "502 Bad Gateway"

The app crashed. Check logs for errors.

---

## 🎉 CONGRATULATIONS!

Your Ghana Lotto Analytics Dashboard is now:
- ✅ Live on the internet
- ✅ Accessible from anywhere
- ✅ Free to run
- ✅ Auto-deploying from GitHub

**Your URL:** `https://ghana-lotto-analytics.onrender.com`

Share it with friends! 
