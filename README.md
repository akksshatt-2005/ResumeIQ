# ResumeIQ

**ResumeIQ** is a web-based resume analysis, ATS compatibility estimation, and job-matching platform built with Python and Flask. It helps students, fresh graduates, and job seekers evaluate their resumes, identify formatting or content gaps, compare their skills against job descriptions, and export a structured PDF report.

---

## Features

- **Multi-Format Resume Upload**: Supports **PDF**, **DOCX**, and **TXT** resumes (`pypdf`, `PyMuPDF`, `python-docx`). Uploaded files are processed temporarily and removed immediately after extraction.
- **Structured Information Extraction**: Uses rule-based parsing, regex patterns, and section-heading detection to extract:
  - Candidate name, email address, and phone number
  - Education and work experience
  - Technical skills
  - Projects and certifications
- **ATS Compatibility Score (0–100)**: Calculates an estimated score across seven weighted categories:
  | Category | Max Score |
  | --- | --- |
  | Contact Information | 15 |
  | Education | 15 |
  | Technical Skills | 20 |
  | Experience | 20 |
  | Projects | 15 |
  | Certifications | 10 |
  | Resume Completeness | 5 |
  | **Total** | **100** |
- **Resume Quality Checker**: Evaluates seven writing and structure checks (resume length, contact information, education, technical skills, practical experience, bullet-point usage, and action verbs) with `PASS` / `NEEDS IMPROVEMENT` statuses and actionable suggestions.
- **Job Matching & Role Recommendations**:
  - Matches extracted skills against a target job description.
  - Compares skill fit across up to three job descriptions side by side.
  - Recommends suitable career roles based on recognized skills.
- **PDF Report Export**: Generates a downloadable analysis report using ReportLab.

> **Note:** The ATS compatibility score is an internal rule-based estimate and does not represent a score from an employer's Applicant Tracking System.

---

## Tech Stack

- **Backend**: Python, Flask, Gunicorn
- **Frontend**: HTML, CSS, Jinja2 templates
- **Document & PDF Processing**: `pypdf`, `PyMuPDF`, `python-docx`, `reportlab`
- **Deployment**: Vercel (serverless Python via `api/index.py` & `vercel.json`) or Render

---

## Project Structure

```text
.
├── api/
│   └── index.py                         # Vercel serverless entrypoint
├── src/
│   ├── ats_scorer.py                    # Weighted ATS compatibility scoring
│   ├── experience_education_extractor.py# Education & experience extraction
│   ├── file_reader.py                   # PDF, DOCX, and TXT text extraction
│   ├── job_matcher.py                   # Single job description matching
│   ├── job_role_recommender.py          # Career role recommendations
│   ├── main.py                          # Core analysis helper
│   ├── multi_job_comparator.py          # Multi-job description comparison
│   ├── pdf_parser.py                    # PyMuPDF-based PDF parsing
│   ├── pdf_report_generator.py          # ReportLab PDF report generation
│   ├── preprocessing.py                 # Text cleaning & normalization
│   ├── resume_analyzer.py               # Main analysis orchestrator
│   ├── resume_parser.py                 # Contact, projects & certs parsing
│   ├── resume_quality_checker.py        # 7-point resume quality assessment
│   ├── resume_suggestions.py            # Improvement suggestions
│   ├── resume_version_comparator.py     # Resume version comparison
│   └── skill_extractor.py               # Technical skill extraction
├── static/
│   └── style.css                        # Stylesheet
├── templates/
│   └── index.html                       # Main dashboard UI
├── tests/                               # Unit & integration tests
├── app.py                               # Flask web application
├── requirements.txt                     # Python dependencies
└── vercel.json                          # Vercel routing configuration
```

---

## Local Setup

1. **Clone the repository**
   ```bash
   git clone <your-repo-url>
   cd <repo-folder>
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
   Open `http://127.0.0.1:5001` in your browser.

---

## Deploying to Vercel

This repository is pre-configured for Vercel:
- `api/index.py` exports the Flask `app` instance.
- `vercel.json` rewrites all routes (`/(.*)`) to `/api/index`.
- Temporary files and PDF exports use `tempfile.gettempdir()` and stateless base64 downloads so everything works in a read-only serverless environment.

To deploy:
1. Push this repository to GitHub.
2. In the [Vercel Dashboard](https://vercel.com/new), import your repository and click **Deploy** (or run `npx vercel --prod` from the project root).
