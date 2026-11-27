# AccessAble - Intelligent Accessibility Assessment and Accommodation Planning Expert System

## Overview
AccessAble is a Python‑based expert system that helps assess the accessibility of built environments (colleges, offices, auditoriums) across six domains and provides accommodation suggestions.

It demonstrates a rule‑based forward‑chaining inference engine, a modern responsive Streamlit dashboard, SQLite persistence, Plotly visualisations and PDF report generation with ReportLab.

> **Disclaimer** – The system provides *preliminary decision support* only. All findings must be verified by qualified accessibility professionals before any real‑world action.

## Tech Stack
- **Python** 3.9+
- **Streamlit** – UI
- **SQLite** – assessment history
- **JSON** – knowledge base (rules)
- **Plotly** – interactive charts
- **ReportLab** – PDF report generation
- **pandas** – data handling (optional but useful)

## Project Structure
```
AccessAble/
│   README.md
│   requirements.txt
│   rules.json               # knowledge base
│
├─ engine/                    # inference engine
│   __init__.py
│   inference.py
│   facts.py
│
├─ ui/                        # Streamlit UI
│   app.py
│   components.py            # reusable UI pieces
│
├─ db/                        # SQLite helpers
│   __init__.py
│   storage.py
│
├─ report/                    # PDF generation
│   __init__.py
│   generator.py
│
├─ data/                      # sample data
│   sample_assessment.json
│
└─ tests/                     # unit tests
    test_inference.py
    test_facts.py
```

## Setup (Windows PowerShell)
```powershell
# 1. Create a virtual environment (optional but recommended)
python -m venv .venv
.\.venv\Scripts\Activate.ps1

# 2. Install dependencies
pip install -r requirements.txt

# 3. Run the application
streamlit run AccessAble\ui\app.py
```

## Running Tests
```powershell
python -m unittest discover -s AccessAble\tests
```

## Features
- **Dashboard** with sidebar navigation (Assessment, History, Insights, About)
- **Assessment Form** covering Mobility, Visual, Hearing, Cognitive, Emergency, Digital domains
- **Forward‑chaining engine** loads 25+ IF‑THEN rules from `rules.json`
- **Gap detection** with priority levels (Low, Medium, High)
- **Accommodation planner** that proposes feasible interim & long‑term solutions based on available resources
- **Explanation view** showing fired rule IDs, matched facts and reasoning
- **Persistence** of each assessment in SQLite (`assessments.db`)
- **Interactive Plotly charts** for domain‑wise findings and priority distribution
- **Downloadable PDF report** (ReportLab) summarising the assessment

## What is still missing?
- A real‑world resource catalogue (the planner only works with the placeholder `resources.json` supplied).
- Extensive rule set – the supplied `rules.json` contains 25 representative rules; you may extend it for production use.
- Authentication / multi‑user support (out of scope for the academic demo).

Feel free to explore, extend the rule base or UI!
