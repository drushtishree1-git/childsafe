# 🤝 Contributing to ChildSafe AI

Thank you for contributing to **ChildSafe – Online Grooming Pattern Detector**!

This document explains our **Git branching strategy** so each team member can work independently without conflicts.

---

## 🌿 Branch Structure

```
main              ← Production-ready code (never push directly)
│
└── develop       ← Integration branch (merge all features here first)
    │
    ├── feature/ml-model          ← AI/NLP model & dataset work
    ├── feature/backend-api       ← FastAPI backend & database
    ├── feature/frontend-dashboard ← Parent Dashboard UI
    └── feature/chrome-extension  ← Chrome Browser Extension
```

---

## 👥 Team Branch Assignments

| Developer Role        | Branch                        | Folder to Work In      |
|-----------------------|-------------------------------|------------------------|
| AI/ML Engineer        | `feature/ml-model`            | `ml/`                  |
| Backend Developer     | `feature/backend-api`         | `backend/`             |
| Frontend Developer    | `feature/frontend-dashboard`  | `frontend/`            |
| Extension Developer   | `feature/chrome-extension`    | `extension/`           |

---

## 🚀 How to Start Working (Each Developer)

### Step 1 — Clone the repository
```bash
git clone https://github.com/drushtishree1-git/childsafe.git
cd childsafe
```

### Step 2 — Switch to your assigned branch
```bash
# AI/ML Engineer
git checkout feature/ml-model

# Backend Developer
git checkout feature/backend-api

# Frontend Developer
git checkout feature/frontend-dashboard

# Chrome Extension Developer
git checkout feature/chrome-extension
```

### Step 3 — Make your changes, then commit
```bash
git add .
git commit -m "feat: describe what you changed"
git push origin feature/your-branch-name
```

### Step 4 — Open a Pull Request
- Go to GitHub → **Pull Requests** → **New Pull Request**
- Base: `develop` ← Compare: `feature/your-branch-name`
- Add description, request review
- Merge after approval ✅

---

## 📋 Commit Message Convention

| Prefix     | Use For                              |
|------------|--------------------------------------|
| `feat:`    | New feature added                    |
| `fix:`     | Bug fix                              |
| `docs:`    | Documentation update                 |
| `style:`   | UI/CSS changes                       |
| `refactor:`| Code restructure (no logic change)   |
| `test:`    | Adding or fixing tests               |
| `chore:`   | Config, dependency, or setup changes |

**Examples:**
```
feat: add isolation attempt pattern detection
fix: correct confidence scoring for moderate risk
style: update dashboard KPI card hover animation
docs: add API endpoint documentation
```

---

## 🔒 Branch Protection Rules (Set on GitHub)

- `main` → Only merge from `develop` via Pull Request
- `develop` → Only merge from `feature/*` branches via Pull Request
- No direct pushes to `main` or `develop`

---

## 🔄 Sync with Latest Changes

Before starting new work, always pull the latest from `develop`:

```bash
git checkout develop
git pull origin develop
git checkout feature/your-branch-name
git merge develop
```

---

## 📌 Quick Reference

```bash
# See all branches
git branch -a

# Create a new sub-feature branch
git checkout -b feature/ml-model-bert-tuning

# Check what changed
git status
git diff

# Undo last commit (keep files)
git reset --soft HEAD~1

# Stash work temporarily
git stash
git stash pop
```
