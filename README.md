# ResumeIQ

**ResumeIQ** is a web-based resume analysis, ATS compatibility estimation, and job-matching platform built with Python and Flask. It helps students, fresh graduates, and job seekers evaluate their resumes, identify formatting or content gaps, compare their skills against job descriptions, and export a structured PDF report.

There is **no JavaScript framework**, **no database**, and **no external AI API** — everything is rule-based Python running on the server.

---

## Table of Contents

- [Features](#features)
- [Tech Stack](#tech-stack)
- [Architecture](#architecture)
- [Request Lifecycle](#request-lifecycle)
- [Module Dependency Graph](#module-dependency-graph)
- [Data Flow](#data-flow)
- [Project Structure](#project-structure)
- [File-by-File Reference](#file-by-file-reference)
- [How the Analysis Works](#how-the-analysis-works)
- [Local Setup](#local-setup)
- [Running Tests](#running-tests)
- [Deploying to Vercel](#deploying-to-vercel)
- [Design Decisions](#design-decisions)

---

## Features

- **Multi-Format Resume Upload** — Supports **PDF**, **DOCX**, and **TXT** resumes. Uploaded files are processed temporarily and removed immediately after extraction.
- **Structured Information Extraction** — Uses rule-based parsing, regex patterns, and section-heading detection to extract:
  - Candidate name, email address, and phone number
  - Education and work experience
  - Technical skills, projects, and certifications
- **ATS Compatibility Score (0–100)** — Calculates an estimated score across seven weighted categories.
- **Resume Quality Checker** — Evaluates seven writing and structure checks with `PASS` / `NEEDS IMPROVEMENT` statuses and actionable suggestions.
- **Job Description Matching** — Matches your skills against a target job description and shows match %, matched skills, and missing skills.
- **Multi-Job Comparison** — Compare skill fit across up to three job descriptions side by side, ranked by best match.
- **Career Role Recommendations** — Recommends top 3 suitable career roles from 5 predefined profiles based on recognized skills.
- **Improvement Suggestions** — Actionable tips based on missing resume sections and job-specific skill gaps.
- **PDF Report Export** — Generates a downloadable 10-section analysis report using ReportLab.
- **Resume Version Comparison** — Compares old vs. new resume to track skill additions, removals, and word count changes *(module ready, not yet exposed in UI)*.

> **Note:** The ATS compatibility score is an internal rule-based estimate and does not represent a score from an employer's Applicant Tracking System.

---

## Tech Stack

| Layer | Technologies |
|-------|-------------|
| **Backend** | Python, Flask, Gunicorn |
| **Frontend** | HTML, CSS, Jinja2 templates (no JS framework) |
| **Document Processing** | `pypdf` (PDF reading), `PyMuPDF` (standalone PDF parsing), `python-docx` (DOCX reading) |
| **PDF Generation** | `reportlab` (A4 styled reports with tables) |
| **Deployment** | Vercel (serverless Python) or Render |

---

## Architecture

The application follows a modular pipeline architecture where the Flask web layer delegates to a central orchestrator (`resume_analyzer.py`), which coordinates all extraction, scoring, and recommendation modules.

```mermaid
flowchart TD
    subgraph USER["🌐 Browser"]
        A["Upload resume + optional job descriptions"]
    end

    subgraph FLASK["⚡ Flask — app.py"]
        B["POST /upload"]
        H["GET /"]
        DL["GET /download/:id"]
    end

    subgraph EXTRACT["📄 Document Extraction"]
        C1["file_reader.py"]
        C2["pdf_parser.py"]
    end

    subgraph PARSE["🔍 Parsing & NLP"]
        D1["resume_parser.py"]
        D2["skill_extractor.py"]
        D3["experience_education_extractor.py"]
        D4["preprocessing.py"]
    end

    subgraph ANALYSIS["📊 Analysis Engines"]
        E1["ats_scorer.py"]
        E2["resume_quality_checker.py"]
        E3["job_matcher.py"]
        E4["multi_job_comparator.py"]
        E5["job_role_recommender.py"]
        E6["resume_suggestions.py"]
        E7["resume_version_comparator.py"]
    end

    subgraph ORCHESTRATOR["🎯 Orchestration"]
        F1["main.py — analyze_resume()"]
        F2["resume_analyzer.py — generate_resume_analysis()"]
    end

    subgraph OUTPUT["📤 Output"]
        G1["index.html — Jinja2 dashboard"]
        G2["pdf_report_generator.py — PDF export"]
    end

    A -->|"multipart/form-data"| B
    B --> C1
    C1 -->|"raw text"| F2
    F2 --> F1
    F1 --> D1
    F1 --> D2
    F2 --> D3
    F2 --> E1
    F2 --> E2
    F2 --> E3
    F2 --> E4
    F2 --> E5
    F2 --> E6
    E4 --> E3
    F2 -->|"report dict"| G1
    F2 -->|"report dict"| G2
    G1 -->|"HTML response"| A
    G2 -->|"PDF file"| DL
    DL -->|"download"| A
```

---

## Request Lifecycle

### Step 1 — Upload & Extraction

| Step | Code | What Happens |
|------|------|-------------|
| 1 | `app.py` → `upload_resume()` | Flask receives the uploaded file, validates extension (pdf/docx/txt), saves to a `tempfile` |
| 2 | `file_reader.py` → `read_resume_file()` | Routes to the correct reader: `pypdf.PdfReader` for PDF, `python-docx.Document` for DOCX, `Path.read_text()` for TXT |
| 3 | Cleanup | Temp file is deleted in a `finally` block regardless of success/failure |

### Step 2 — Parsing (Extracting Structured Fields)

| Module | Function | Input → Output |
|--------|----------|---------------|
| `resume_parser.py` | `parse_resume(text)` | Raw text → `{name, email, phone, education[], skills[], experience[], projects[], certifications[]}` |
| `skill_extractor.py` | `extract_skills(text)` | Raw text → list of matched skill strings from a 22-item dictionary |
| `experience_education_extractor.py` | `extract_education_experience(text)` | Raw text → `{education[], experience[]}` using section-heading detection |
| `main.py` | `analyze_resume(text)` | Calls `parse_resume` + `extract_skills` → `{resume_details, skills}` |

**How name extraction works:** Takes the first non-blank line of the resume that contains no digits, `@`, or URLs — a simple heuristic that works for conventionally formatted resumes.

**How section detection works:** Each line is stripped and lowercased, then matched against `SECTION_ALIASES` (e.g. `"technical skills"` → `skills`, `"employment history"` → `experience`). Lines after a recognized heading are collected into that section until a new heading appears.

**Skill dictionary** (22 skills): Python, Java, C++, C, SQL, HTML, CSS, JavaScript, Machine Learning, Deep Learning, Artificial Intelligence, TensorFlow, PyTorch, Pandas, NumPy, Scikit-learn, React, Git, GitHub, Flask, Django, Excel. Matching is case-insensitive with word-boundary regex.

### Step 3 — Analysis & Scoring

All orchestrated by `resume_analyzer.py` → `generate_resume_analysis()`. See [How the Analysis Works](#how-the-analysis-works) for detailed scoring rules.

### Step 4 — Rendering & Export

| Output | How |
|--------|-----|
| **Dashboard** | `app.py` passes the full `report` dict to `templates/index.html`. Jinja2 iterates over ATS breakdown, quality checks, job matches, role recommendations, and suggestions to render the single-page dashboard. |
| **PDF Report** | `pdf_report_generator.py` uses ReportLab to build a 10-section A4 document. The PDF is written to `/tmp/resumeiq_reports/` and either served via `GET /download/:id` or embedded as a base64 `data:` URI for serverless environments. |

---

## Module Dependency Graph

Shows which source file imports which — follow the arrows to trace any call chain.

```mermaid
flowchart LR
    app["app.py"]
    fr["file_reader.py"]
    ra["resume_analyzer.py"]
    main["main.py"]
    rp["resume_parser.py"]
    se["skill_extractor.py"]
    eee["experience_education_extractor.py"]
    ats["ats_scorer.py"]
    rqc["resume_quality_checker.py"]
    jm["job_matcher.py"]
    mjc["multi_job_comparator.py"]
    jrr["job_role_recommender.py"]
    rs["resume_suggestions.py"]
    rvc["resume_version_comparator.py"]
    prg["pdf_report_generator.py"]

    app --> fr
    app --> ra
    app --> prg
    ra --> main
    ra --> eee
    ra --> ats
    ra --> rqc
    ra --> jm
    ra --> mjc
    ra --> jrr
    ra --> rs
    ra --> rvc
    main --> rp
    main --> se
    mjc --> jm
    rvc --> main
```

---

## Data Flow

```mermaid
flowchart LR
    PDF["PDF / DOCX / TXT"] -->|"file_reader"| RAW["Raw Text"]
    RAW -->|"resume_parser"| STRUCT["Structured Data"]
    RAW -->|"skill_extractor"| SKILLS["Skills List"]
    RAW -->|"edu_exp_extractor"| EDUEXP["Education & Experience"]
    STRUCT --> RESUME_DATA["resume_data dict"]
    SKILLS --> RESUME_DATA
    EDUEXP --> RESUME_DATA
    RESUME_DATA --> ATS["ATS Score 0-100"]
    RESUME_DATA --> QUALITY["Quality Score 0-100"]
    SKILLS --> MATCH["Job Match %"]
    SKILLS --> ROLES["Top 3 Roles"]
    RESUME_DATA --> SUGGEST["Suggestions"]
    ATS --> REPORT["Final Report Dict"]
    QUALITY --> REPORT
    MATCH --> REPORT
    ROLES --> REPORT
    SUGGEST --> REPORT
    REPORT --> HTML["Jinja2 Dashboard"]
    REPORT --> PDFOUT["PDF Report"]
```

---

## Project Structure

```text
.
├── api/
│   └── index.py                           # Vercel serverless entrypoint
├── src/
│   ├── ats_scorer.py                      # Weighted ATS compatibility scoring
│   ├── experience_education_extractor.py  # Education & experience section parser
│   ├── file_reader.py                     # PDF, DOCX, and TXT text extraction
│   ├── job_matcher.py                     # Single job description skill matching
│   ├── job_role_recommender.py            # Career role recommendations
│   ├── main.py                            # Core analysis glue (parse + skills)
│   ├── multi_job_comparator.py            # Multi-job description comparison
│   ├── pdf_parser.py                      # PyMuPDF-based PDF parsing (standalone)
│   ├── pdf_report_generator.py            # ReportLab PDF report generation
│   ├── preprocessing.py                   # Text cleaning & normalization
│   ├── resume_analyzer.py                 # Main analysis orchestrator
│   ├── resume_parser.py                   # Contact info, sections & certs parsing
│   ├── resume_quality_checker.py          # 7-point resume quality assessment
│   ├── resume_suggestions.py              # Improvement suggestions generator
│   ├── resume_version_comparator.py       # Old vs. new resume comparison
│   └── skill_extractor.py                 # Technical skill extraction (22 skills)
├── static/
│   └── style.css                          # Additional stylesheet
├── templates/
│   └── index.html                         # Single-page dashboard (upload + results)
├── tests/
│   ├── test_experience_education_extractor.py
│   ├── test_file_reader.py
│   ├── test_main.py
│   ├── test_resume_analyzer.py
│   └── test_skill_extractor.py
├── app.py                                 # Flask web application (routes & logic)
├── ARCHITECTURE.md                        # Detailed architecture documentation
├── requirements.txt                       # Python dependencies
└── vercel.json                            # Vercel routing configuration
```

---

## File-by-File Reference

### Web Layer

| File | Lines | Purpose |
|------|-------|---------|
| `app.py` | 179 | Flask application: routes (`/`, `/upload`, `/download/:id`), file validation, temp file lifecycle, wires extraction → analysis → rendering |
| `api/index.py` | 8 | Vercel serverless entrypoint: adds project root to `sys.path` and re-exports `app` |
| `vercel.json` | 7 | Rewrites all routes `/(.*) → /api/index` for Vercel |

### Source Modules (`src/`)

| File | Lines | Key Function | Role |
|------|-------|-------------|------|
| `main.py` | 20 | `analyze_resume(text)` | Glue: calls `parse_resume` + `extract_skills`, returns combined dict |
| `resume_parser.py` | 126 | `parse_resume(text)` | Regex extraction of name/email/phone + section-heading detection for 5 section types |
| `skill_extractor.py` | 40 | `extract_skills(text)` | Word-boundary regex match against 22-skill dictionary |
| `experience_education_extractor.py` | 61 | `extract_education_experience(text)` | Section-heading parser focused on education & experience |
| `preprocessing.py` | 75 | `preprocess_resume(text)` | Lowercase → clean whitespace → clean punctuation → tokenize → remove stopwords |
| `file_reader.py` | 41 | `read_resume_file(path)` | Dispatches to `pypdf` / `python-docx` / plain text by extension |
| `pdf_parser.py` | 103 | `extract_text_from_pdf(path)` | PyMuPDF-based PDF extractor with encryption check (standalone script) |
| `ats_scorer.py` | 111 | `calculate_ats_score(data, text)` | 7-category weighted scoring → `{total_score, max_score, breakdown}` |
| `resume_quality_checker.py` | 167 | `check_resume_quality(text, data)` | 7 binary checks → `{quality_score, checks[], suggestions[]}` |
| `job_matcher.py` | 52 | `match_job_description(skills, jd)` | Extracts skills from JD, computes intersection → `{match_percentage, matched, missing}` |
| `multi_job_comparator.py` | 39 | `compare_multiple_jobs(skills, jds)` | Loops `match_job_description` over up to 3 JDs → ranked comparisons |
| `job_role_recommender.py` | 64 | `recommend_job_roles(skills)` | Maps skills to 5 role profiles → top-3 recommendations |
| `resume_suggestions.py` | 69 | `generate_resume_suggestions(data, match)` | Checks for missing fields → list of improvement strings |
| `resume_version_comparator.py` | 35 | `compare_resume_versions(old, new)` | Skill diff + word count diff between two resume texts |
| `pdf_report_generator.py` | 341 | `generate_pdf_report(report, path)` | ReportLab A4 PDF with 10 sections including styled tables |

### Frontend

| File | Lines | Purpose |
|------|-------|---------|
| `templates/index.html` | 1508 | Full single-page dashboard: upload form, ATS score with progress bars, quality checks, job match results, role recommendations, PDF download. Dark theme with Manrope + DM Mono fonts. All CSS is inlined in `<style>`. |
| `static/style.css` | ~100 | Additional/fallback stylesheet |

### Tests

| File | What It Tests |
|------|--------------|
| `tests/test_main.py` | `analyze_resume()` returns `resume_details` and `skills` keys |
| `tests/test_file_reader.py` | TXT reading, unsupported format error, missing file error |
| `tests/test_skill_extractor.py` | Verifies Python, Java, SQL, ML, TensorFlow extraction |
| `tests/test_resume_analyzer.py` | Full `generate_resume_analysis()` integration: skills, education, experience, observations |
| `tests/test_experience_education_extractor.py` | Section heading detection for education and work experience |

---

## How the Analysis Works

### ATS Compatibility Score

Scored out of **100** across 7 weighted categories:

| Category | Max | Scoring Rule |
|----------|-----|-------------|
| Contact Information | 15 | +5 each for name, email, phone |
| Education | 15 | 15 if section non-empty, else 0 |
| Technical Skills | 20 | ≥5 skills → 20 · ≥3 → 15 · ≥1 → 10 · 0 → 0 |
| Experience | 20 | 20 if section non-empty, else 0 |
| Projects | 15 | 15 if section non-empty, else 0 |
| Certifications | 10 | 10 if section non-empty, else 0 |
| Resume Completeness | 5 | ≥150 words → 5 · ≥80 → 3 · ≥40 → 1 · else 0 |

### Resume Quality Checker

7 binary checks, each **Passed** or **Needs Improvement**:

1. **Resume Length** — 150–1000 words is ideal
2. **Contact Information** — email and phone both present
3. **Education** — section is non-empty
4. **Technical Skills** — at least 3 skills identified
5. **Practical Experience** — projects or experience section present
6. **Bullet Points** — at least 3 bullet-point lines detected (`-`, `•`, `*`, or `1.`)
7. **Action Verbs** — at least 2 of 12 tracked verbs found: *developed, created, built, designed, implemented, managed, analyzed, improved, led, tested, organized, achieved*

**Quality Score** = `(passed_checks / 7) × 100`, rounded.

### Job Role Recommendations

Skills are matched against 5 predefined role profiles:

| Role | Expected Skills |
|------|----------------|
| AI/ML Engineer | python, machine learning, deep learning, tensorflow, pytorch, scikit-learn, numpy, pandas, nlp |
| Data Analyst | python, sql, excel, power bi, tableau, pandas, numpy, data science |
| Web Developer | html, css, javascript, python, flask, django |
| Software Developer | python, java, c++, javascript, sql, git |
| Data Scientist | python, sql, machine learning, data science, pandas, numpy, scikit-learn |

The **top 3** roles by match percentage are returned.

### Job Description Matching

Skills mentioned in the user-provided job description are extracted using the same keyword dictionary. The match result includes:
- **Match percentage** — `matched / required × 100`
- **Matched skills** — skills found in both resume and JD
- **Missing skills** — skills in the JD but not in the resume

---

## Local Setup

1. **Clone the repository**
   ```bash
   git clone https://github.com/akksshatt-2005/ResumeIQ.git
   cd ResumeIQ
   ```

2. **Create and activate a virtual environment**
   ```bash
   python3 -m venv venv
   source venv/bin/activate   # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Run the application**
   ```bash
   python app.py
   ```
   Open [http://127.0.0.1:5001](http://127.0.0.1:5001) in your browser.

---

## Running Tests

```bash
# Run all tests
python -m pytest tests/

# Run individual test files
python tests/test_file_reader.py
python tests/test_skill_extractor.py
python tests/test_resume_analyzer.py
python tests/test_experience_education_extractor.py
python tests/test_main.py
```

---

## Deploying to Vercel

This repository is pre-configured for Vercel's Python serverless runtime:

- `api/index.py` exports the Flask `app` instance.
- `vercel.json` rewrites all routes (`/(.*)`) to `/api/index`.
- Temporary files use `tempfile.gettempdir()` (writable `/tmp` on Vercel).
- PDF downloads use stateless base64 `data:` URIs so they work without persistent file storage.

**To deploy:**
1. Push this repository to GitHub.
2. In the [Vercel Dashboard](https://vercel.com/new), import your repository and click **Deploy**.
3. Or from your terminal: `npx vercel --prod`

---

## Design Decisions

| Decision | Rationale |
|----------|-----------|
| **No database** | Resumes are processed in-memory from temp files. No user accounts, sessions, or persistence needed. |
| **No AI/ML** | All analysis is rule-based: regex parsing, keyword dictionaries, threshold scoring. Keeps the app lightweight and self-contained. |
| **Single template** | The entire UI is one `index.html` with inlined CSS — upload form and results dashboard in the same page for simplicity. |
| **Stateless PDF download** | On Vercel (read-only filesystem), the PDF is base64-encoded into a `data:` URI. On traditional hosts (Render), the file-based `/download/:id` route still works. |
| **Dual PDF libraries** | `pypdf` is used by the web flow (`file_reader.py`); `PyMuPDF` exists in `pdf_parser.py` as a standalone script with extra features (encryption detection, page-by-page logging). |
| **22-skill dictionary** | A curated set covering the most common tech skills for students and fresh graduates. Easily extensible by adding to the `SKILLS` list in `skill_extractor.py`. |
