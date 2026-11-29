# ResumeIQ — Repository Overview

A complete walkthrough of the codebase: how every module connects, what data flows where, and how the full analysis pipeline works from upload to PDF export.

---

## 1. What ResumeIQ Does

ResumeIQ is a **server-rendered** Flask web application. A user uploads a resume (PDF, DOCX, or TXT), and the backend immediately:

1. Extracts the raw text from the document
2. Parses out structured profile data (name, email, phone, sections)
3. Identifies technical skills from a predefined dictionary
4. Scores ATS compatibility across 7 weighted categories (out of 100)
5. Runs a 7-point resume quality assessment (pass / needs improvement)
6. Matches skills against up to 3 job descriptions provided by the user
7. Recommends best-fit career roles
8. Generates improvement suggestions
9. Renders the full analysis dashboard in a single-page Jinja2 template
10. Produces a downloadable PDF report via ReportLab

There is **no JavaScript framework**, **no database**, and **no external AI API**. Everything is rule-based Python running on the server.

---

## 2. Architecture Diagram

```mermaid
flowchart TD
    subgraph USER["Browser"]
        A["Upload resume + optional job descriptions"]
    end

    subgraph FLASK["Flask — app.py"]
        B["POST /upload"]
        H["GET /"]
        DL["GET /download/:id"]
    end

    subgraph EXTRACT["Document Extraction"]
        C1["file_reader.py"]
        C2["pdf_parser.py"]
    end

    subgraph PARSE["Parsing & NLP"]
        D1["resume_parser.py"]
        D2["skill_extractor.py"]
        D3["experience_education_extractor.py"]
        D4["preprocessing.py"]
    end

    subgraph ANALYSIS["Analysis Engines"]
        E1["ats_scorer.py"]
        E2["resume_quality_checker.py"]
        E3["job_matcher.py"]
        E4["multi_job_comparator.py"]
        E5["job_role_recommender.py"]
        E6["resume_suggestions.py"]
        E7["resume_version_comparator.py"]
    end

    subgraph ORCHESTRATOR["Orchestration"]
        F1["main.py — analyze_resume()"]
        F2["resume_analyzer.py — generate_resume_analysis()"]
    end

    subgraph OUTPUT["Output"]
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

## 3. Request Lifecycle (Step by Step)

### 3.1 Upload & Extraction

| Step | Code | What happens |
|------|------|-------------|
| 1 | `app.py` → `upload_resume()` | Flask receives the uploaded file, validates extension (pdf/docx/txt), saves to a `tempfile` |
| 2 | `file_reader.py` → `read_resume_file()` | Routes to the correct reader by extension: `pypdf.PdfReader` for PDF, `python-docx.Document` for DOCX, plain `Path.read_text()` for TXT |
| 3 | Cleanup | Temp file is deleted in a `finally` block regardless of success/failure |

> [!NOTE]
> `pdf_parser.py` provides a separate PyMuPDF-based extractor (`extract_text_from_pdf`) with page-by-page logging and encrypted-PDF detection. It is used as a standalone script (`if __name__ == "__main__"`) but is **not** called from the web flow — `file_reader.py` uses `pypdf` instead.

### 3.2 Parsing (extracting structured fields)

| Module | Function | Input → Output |
|--------|----------|---------------|
| `resume_parser.py` | `parse_resume(text)` | Raw text → `{name, email, phone, education[], skills[], experience[], projects[], certifications[]}` |
| `skill_extractor.py` | `extract_skills(text)` | Raw text → list of matched skill strings from a 22-item dictionary |
| `experience_education_extractor.py` | `extract_education_experience(text)` | Raw text → `{education[], experience[]}` using section-heading detection |
| `main.py` | `analyze_resume(text)` | Calls `parse_resume` + `extract_skills` → `{resume_details, skills}` |

**How name extraction works:** Takes the first non-blank line of the resume that contains no digits, `@`, or URLs — a simple heuristic that works for conventionally formatted resumes.

**How section detection works:** Each line is stripped and lowercased, then matched against `SECTION_ALIASES` (e.g. `"technical skills"` → `skills`, `"employment history"` → `experience`). Lines after a recognized heading are collected into that section until a new heading appears.

**Skill dictionary** (22 skills): Python, Java, C++, C, SQL, HTML, CSS, JavaScript, Machine Learning, Deep Learning, Artificial Intelligence, TensorFlow, PyTorch, Pandas, NumPy, Scikit-learn, React, Git, GitHub, Flask, Django, Excel. Matching is case-insensitive with word-boundary regex.

### 3.3 Analysis & Scoring

All orchestrated by `resume_analyzer.py` → `generate_resume_analysis()`:

#### ATS Compatibility Score (`ats_scorer.py`)

| Category | Max | Scoring Rule |
|----------|-----|-------------|
| Contact Information | 15 | +5 each for name, email, phone |
| Education | 15 | 15 if section non-empty, else 0 |
| Technical Skills | 20 | ≥5 skills → 20, ≥3 → 15, ≥1 → 10, 0 → 0 |
| Experience | 20 | 20 if section non-empty, else 0 |
| Projects | 15 | 15 if section non-empty, else 0 |
| Certifications | 10 | 10 if section non-empty, else 0 |
| Resume Completeness | 5 | ≥150 words → 5, ≥80 → 3, ≥40 → 1, else 0 |

#### Resume Quality Checker (`resume_quality_checker.py`)

7 binary checks, each **Passed** or **Needs Improvement**:

1. **Resume Length** — 150–1000 words
2. **Contact Information** — email and phone present
3. **Education** — section non-empty
4. **Technical Skills** — ≥3 skills identified
5. **Practical Experience** — projects or experience present
6. **Bullet Points** — ≥3 bullet-point lines detected via regex (`-`, `•`, `*`, or `1.`)
7. **Action Verbs** — ≥2 of 12 tracked verbs found (developed, created, built, designed, implemented, managed, analyzed, improved, led, tested, organized, achieved)

Quality score = `(passed_checks / 7) × 100`, rounded.

#### Job Matching (`job_matcher.py` & `multi_job_comparator.py`)

- **Single match**: Extracts skills from the job description text using the same 23-skill dictionary → computes `matched`, `missing`, and `match_percentage`.
- **Multi-job**: Runs `match_job_description` for each of up to 3 job descriptions → ranks them by match percentage → identifies the best match.

#### Role Recommendations (`job_role_recommender.py`)

Maps resume skills against 5 predefined role profiles:

| Role | Expected Skills |
|------|----------------|
| AI/ML Engineer | python, machine learning, deep learning, tensorflow, pytorch, scikit-learn, numpy, pandas, nlp |
| Data Analyst | python, sql, excel, power bi, tableau, pandas, numpy, data science |
| Web Developer | html, css, javascript, python, flask, django |
| Software Developer | python, java, c++, javascript, sql, git |
| Data Scientist | python, sql, machine learning, data science, pandas, numpy, scikit-learn |

Returns the **top 3** roles sorted by match percentage.

#### Suggestions (`resume_suggestions.py`)

Generates a list of actionable improvement strings based on what is missing from `resume_data` (name, email, phone, education, ≥5 skills, projects, experience, certifications) and any `missing_skills` from the job match.

#### Version Comparison (`resume_version_comparator.py`)

Compares an old resume vs. the current one: skill diff (added/removed), word count change. This module is wired into `generate_resume_analysis()` but the web UI does **not** currently expose an old-resume upload field.

### 3.4 Rendering & Export

| Output | How |
|--------|-----|
| **Dashboard** | `app.py` passes the full `report` dict to `templates/index.html`. Jinja2 iterates over ATS breakdown, quality checks, job matches, role recommendations, and suggestions to render the single-page dashboard. |
| **PDF Report** | `pdf_report_generator.py` uses ReportLab to build a 10-section A4 document with styled tables and bullet lists. The PDF is written to `/tmp/resumeiq_reports/` and either served via `GET /download/:id` or embedded as a base64 `data:` URI for stateless serverless environments. |

---

## 4. Module Dependency Graph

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

## 5. File-by-File Reference

### Web Layer

| File | Lines | Purpose |
|------|-------|---------|
| [`app.py`](file:///Users/akshatsrivastava/Desktop/new%20project/app.py) | 179 | Flask application: routes (`/`, `/upload`, `/download/:id`), file validation, temp file lifecycle, wires extraction → analysis → rendering |
| [`api/index.py`](file:///Users/akshatsrivastava/Desktop/new%20project/api/index.py) | 8 | Vercel serverless entrypoint: adds project root to `sys.path` and re-exports `app` |
| [`vercel.json`](file:///Users/akshatsrivastava/Desktop/new%20project/vercel.json) | 7 | Rewrites all routes `/(.*) → /api/index` for Vercel |

### Source Modules (`src/`)

| File | Lines | Key Function | Role |
|------|-------|-------------|------|
| [`main.py`](file:///Users/akshatsrivastava/Desktop/new%20project/src/main.py) | 20 | `analyze_resume(text)` | Glue: calls `parse_resume` + `extract_skills`, returns combined dict |
| [`resume_parser.py`](file:///Users/akshatsrivastava/Desktop/new%20project/src/resume_parser.py) | 126 | `parse_resume(text)` | Regex extraction of name/email/phone, section-heading detection for education/skills/experience/projects/certifications |
| [`skill_extractor.py`](file:///Users/akshatsrivastava/Desktop/new%20project/src/skill_extractor.py) | 40 | `extract_skills(text)` | Word-boundary regex match against 22-skill dictionary |
| [`experience_education_extractor.py`](file:///Users/akshatsrivastava/Desktop/new%20project/src/experience_education_extractor.py) | 61 | `extract_education_experience(text)` | Section-heading parser focused on education & experience, stops on other headings |
| [`preprocessing.py`](file:///Users/akshatsrivastava/Desktop/new%20project/src/preprocessing.py) | 75 | `preprocess_resume(text)` | Lowercase → clean whitespace → clean punctuation → tokenize → remove stopwords. Available but **not called** from the web flow |
| [`file_reader.py`](file:///Users/akshatsrivastava/Desktop/new%20project/src/file_reader.py) | 41 | `read_resume_file(path)` | Dispatches to `pypdf` / `python-docx` / plain text by extension |
| [`pdf_parser.py`](file:///Users/akshatsrivastava/Desktop/new%20project/src/pdf_parser.py) | 103 | `extract_text_from_pdf(path)` | PyMuPDF-based PDF extractor with encryption check; standalone script, **not used by web flow** |
| [`ats_scorer.py`](file:///Users/akshatsrivastava/Desktop/new%20project/src/ats_scorer.py) | 111 | `calculate_ats_score(data, text)` | 7-category weighted scoring → `{total_score, max_score, breakdown}` |
| [`resume_quality_checker.py`](file:///Users/akshatsrivastava/Desktop/new%20project/src/resume_quality_checker.py) | 167 | `check_resume_quality(text, data)` | 7 binary checks → `{quality_score, checks[], suggestions[]}` |
| [`job_matcher.py`](file:///Users/akshatsrivastava/Desktop/new%20project/src/job_matcher.py) | 52 | `match_job_description(skills, jd)` | Extracts skills from JD text, computes intersection → `{match_percentage, matched, missing}` |
| [`multi_job_comparator.py`](file:///Users/akshatsrivastava/Desktop/new%20project/src/multi_job_comparator.py) | 39 | `compare_multiple_jobs(skills, jds)` | Loops `match_job_description` over up to 3 JDs → ranked comparisons |
| [`job_role_recommender.py`](file:///Users/akshatsrivastava/Desktop/new%20project/src/job_role_recommender.py) | 64 | `recommend_job_roles(skills)` | Maps skills to 5 role profiles → top-3 recommendations |
| [`resume_suggestions.py`](file:///Users/akshatsrivastava/Desktop/new%20project/src/resume_suggestions.py) | 69 | `generate_resume_suggestions(data, match)` | Checks for missing fields → list of improvement strings |
| [`resume_version_comparator.py`](file:///Users/akshatsrivastava/Desktop/new%20project/src/resume_version_comparator.py) | 35 | `compare_resume_versions(old, new)` | Skill diff + word count diff between two resume texts |
| [`pdf_report_generator.py`](file:///Users/akshatsrivastava/Desktop/new%20project/src/pdf_report_generator.py) | 341 | `generate_pdf_report(report, path)` | ReportLab A4 PDF with 10 sections: details, ATS table, skills, education, experience, suggestions, quality, roles, job match, multi-job comparison |

### Frontend

| File | Lines | Purpose |
|------|-------|---------|
| [`templates/index.html`](file:///Users/akshatsrivastava/Desktop/new%20project/templates/index.html) | 1508 | Full single-page dashboard: upload form, ATS score with progress bars, quality checks, job match results, role recommendations, PDF download link. All CSS is inlined in `<style>`. Dark theme with Manrope + DM Mono fonts. |
| [`static/style.css`](file:///Users/akshatsrivastava/Desktop/new%20project/static/style.css) | ~100 | Additional/fallback stylesheet (most styling is in the HTML `<style>` block) |

### Tests

| File | What it tests |
|------|--------------|
| [`tests/test_main.py`](file:///Users/akshatsrivastava/Desktop/new%20project/tests/test_main.py) | `analyze_resume()` returns `resume_details` and `skills` keys |
| [`tests/test_file_reader.py`](file:///Users/akshatsrivastava/Desktop/new%20project/tests/test_file_reader.py) | TXT reading, unsupported format error, missing file error |
| [`tests/test_skill_extractor.py`](file:///Users/akshatsrivastava/Desktop/new%20project/tests/test_skill_extractor.py) | Verifies Python, Java, SQL, ML, TensorFlow extraction |
| [`tests/test_resume_analyzer.py`](file:///Users/akshatsrivastava/Desktop/new%20project/tests/test_resume_analyzer.py) | Full `generate_resume_analysis()` integration: skills, education, experience, observations |
| [`tests/test_experience_education_extractor.py`](file:///Users/akshatsrivastava/Desktop/new%20project/tests/test_experience_education_extractor.py) | Section heading detection for education and work experience |

---

## 6. Data Flow Summary

```mermaid
flowchart LR
    PDF["PDF / DOCX / TXT"] -->|"file_reader"| RAW["Raw Text"]
    RAW -->|"resume_parser"| STRUCT["Structured Data<br/>(name, email, phone,<br/>sections)"]
    RAW -->|"skill_extractor"| SKILLS["Skills List"]
    RAW -->|"edu_exp_extractor"| EDUEXP["Education &<br/>Experience"]
    STRUCT --> RESUME_DATA["resume_data dict"]
    SKILLS --> RESUME_DATA
    EDUEXP --> RESUME_DATA
    RESUME_DATA --> ATS["ATS Score<br/>0-100"]
    RESUME_DATA --> QUALITY["Quality Score<br/>0-100 + 7 checks"]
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

## 7. Key Design Decisions

| Decision | Detail |
|----------|--------|
| **No database** | Resumes are processed in-memory from temp files. No user accounts or persistence. |
| **No AI/ML** | All analysis is rule-based: regex parsing, keyword dictionaries, threshold scoring. |
| **Single template** | The entire UI is one 1500-line `index.html` with inlined CSS — upload form and results dashboard in the same page. |
| **Stateless PDF download** | On Vercel (read-only filesystem), the PDF is base64-encoded into a `data:` URI so the download works without a persistent `/download/:id` route. On traditional hosts (Render), the file-based download route still works. |
| **Dual PDF libraries** | `pypdf` is used by the web flow (`file_reader.py`); `PyMuPDF` exists in `pdf_parser.py` as a standalone script but isn't wired into the web routes. |

> [!IMPORTANT]
> `preprocessing.py` (lowercase, tokenize, stopword removal) and `resume_version_comparator.py` (old vs. new resume diff) are fully implemented but **not actively used** in the current web flow. They are ready to be integrated when needed.
