# 🔧 GitHub Repository Setup

## Change to New Repository

### Step 1: Check Current Remote

```bash
git remote -v
```

This shows your current GitHub repository.

### Step 2: Remove Old Remote

```bash
git remote remove origin
```

### Step 3: Add New Remote

Replace `YOUR_USERNAME` and `YOUR_REPO_NAME` with your actual GitHub details:

```bash
git remote add origin https://github.com/YOUR_USERNAME/YOUR_REPO_NAME.git
```

Or if using SSH:

```bash
git remote add origin git@github.com:YOUR_USERNAME/YOUR_REPO_NAME.git
```

### Step 4: Verify New Remote

```bash
git remote -v
```

Should show your new repository URL.

### Step 5: Push to New Repository

```bash
# First time push
git branch -M main
git push -u origin main
```

---

## Complete Git Commands

```bash
# 1. Check current status
git status

# 2. Add all files
git add .

# 3. Commit changes
git commit -m "Complete AQI forecasting system with all features working"

# 4. Remove old remote
git remote remove origin

# 5. Add new remote (replace with your repo URL)
git remote add origin https://github.com/YOUR_USERNAME/YOUR_REPO_NAME.git

# 6. Push to new repository
git push -u origin main
```

---

## If You Get Errors

### Error: "failed to push some refs"

```bash
# Pull first, then push
git pull origin main --allow-unrelated-histories
git push -u origin main
```

### Error: "remote origin already exists"

```bash
# Remove and add again
git remote remove origin
git remote add origin https://github.com/YOUR_USERNAME/YOUR_REPO_NAME.git
```

### Error: "branch main does not exist"

```bash
# Create main branch
git branch -M main
git push -u origin main
```

---

## Create .gitignore (Recommended)

Before pushing, create a `.gitignore` file to exclude unnecessary files:

```bash
# Create .gitignore
cat > .gitignore << 'EOF'
# Python
__pycache__/
*.py[cod]
*$py.class
*.so
.Python
env/
venv/
ENV/
*.egg-info/
dist/
build/

# Node
node_modules/
npm-debug.log
yarn-error.log
.env

# IDE
.vscode/
.idea/
*.swp
*.swo
*~

# OS
.DS_Store
Thumbs.db

# Data (large files)
*.csv
*.h5
*.joblib
*.pkl
data/collected/
data/real_collected/
data/manual_downloads/

# Models (large files)
models/*.h5
models/*.joblib
models/*.pkl

# Logs
*.log

# Temporary
*.tmp
*.bak
test_*.html
EOF
```

---

## What to Push vs Not Push

### ✅ Push These:
- Source code (`.py`, `.js`, `.jsx`)
- Configuration files (`package.json`, `requirements.txt`)
- Documentation (`.md` files)
- Small sample data (if < 1MB)

### ❌ Don't Push These:
- `node_modules/` (too large)
- Model files (`.h5`, `.joblib` - too large)
- Large datasets (`.csv` files)
- Environment files (`.env` with secrets)
- IDE settings

---

## Quick Setup Script

Save this as `setup_github.sh`:

```bash
#!/bin/bash

echo "GitHub Repository Setup"
echo "======================="

# Get new repository URL
read -p "Enter your new GitHub repository URL: " REPO_URL

# Remove old remote
echo "Removing old remote..."
git remote remove origin 2>/dev/null || true

# Add new remote
echo "Adding new remote..."
git remote add origin $REPO_URL

# Verify
echo "Verifying remote..."
git remote -v

# Add and commit
echo "Adding files..."
git add .

echo "Committing..."
git commit -m "Complete AQI forecasting system with all features"

# Push
echo "Pushing to new repository..."
git push -u origin main

echo "Done!"
```

Run with:
```bash
bash setup_github.sh
```

---

## After Pushing

### Update README.md

Add your new repository URL to the README:

```markdown
## 🔗 Repository

GitHub: https://github.com/YOUR_USERNAME/YOUR_REPO_NAME
```

### Add Repository Description

On GitHub:
1. Go to your repository
2. Click "About" (gear icon)
3. Add description: "AI-Powered Air Quality Prediction System with LSTM forecasting"
4. Add topics: `air-quality`, `machine-learning`, `lstm`, `forecasting`, `python`, `react`

---

## Summary Commands

```bash
# Quick setup
git remote remove origin
git remote add origin https://github.com/YOUR_USERNAME/YOUR_REPO_NAME.git
git add .
git commit -m "Complete AQI forecasting system"
git push -u origin main
```

Done! Your code is now in the new repository! 🎉
