# RailBot Web (Flask) - Railway deployment

## 1) Run locally
```bash
cd "C:\Users\psid2\Desktop\railway_web"
python app.py
```
Open: http://127.0.0.1:5000

## 2) Create GitHub repo + push code
> Prereq: Git installed + you are logged into GitHub.

```bash
cd "C:\Users\psid2\Desktop\railway_web"
git init
git add .
git commit -m "Initial commit"
```
Then:
- Create a new repo on GitHub (e.g., `railbot-web`)
- Copy the repo URL (HTTPS)
- Set the remote + push:

```bash
git branch -M main
git remote add origin <PASTE_YOUR_GITHUB_REPO_URL>
git push -u origin main
```

## 3) Deploy on Railway
- Go to https://railway.app
- New Project -> Import from GitHub
- Choose this repo
- Build command: (leave default; Railway uses Procfile)
- Framework/Start command: uses `Procfile` (gunicorn)
- Deploy

After deploy:
- Railway gives a public URL.

