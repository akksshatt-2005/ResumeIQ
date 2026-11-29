import re

from skill_extractor import SKILLS

ROLE_SKILL_FALLBACKS = [
    (
        ("llm", "generative ai", "genai", "prompt"),
        [
            "python", "llm", "prompt engineering", "sft",
            "machine learning", "nlp", "pytorch", "tensorflow",
            "rag", "langchain", "hugging face"
        ]
    ),
    (
        ("ai", "ml", "machine learning", "deep learning"),
        [
            "python", "machine learning", "deep learning",
            "artificial intelligence", "tensorflow", "pytorch",
            "scikit-learn", "numpy", "pandas", "nlp"
        ]
    ),
    (
        ("full stack", "full-stack", "fullstack"),
        [
            "javascript", "typescript", "react", "node.js",
            "express.js", "postgresql", "mongodb", "html", "css", "git"
        ]
    ),
    (
        ("frontend", "front-end", "ui"),
        [
            "html", "css", "javascript", "typescript",
            "react", "tailwind css", "next.js", "git"
        ]
    ),
    (
        ("backend", "back-end", "api"),
        [
            "python", "node.js", "express.js", "sql",
            "postgresql", "mongodb", "redis", "restful apis", "docker", "git"
        ]
    ),
    (
        ("data analyst", "analytics", "business intelligence"),
        [
            "python", "sql", "excel", "power bi",
            "tableau", "pandas", "numpy"
        ]
    ),
    (
        ("data scientist", "data science"),
        [
            "python", "sql", "machine learning", "data science",
            "pandas", "numpy", "scikit-learn"
        ]
    ),
    (
        ("devops", "cloud", "sre"),
        [
            "linux", "bash", "docker", "kubernetes",
            "aws", "ci/cd", "git", "terraform"
        ]
    ),
    (
        ("software", "developer", "engineer", "sde", "intern"),
        [
            "python", "java", "c++", "javascript",
            "sql", "git", "github"
        ]
    ),
]


def match_job_description(resume_skills, job_description):

    job_description_lower = (job_description or "").lower()

    normalized_resume_skills = {
        skill.lower().strip() for skill in resume_skills
    }

    required_skills = []

    for skill in SKILLS:
        pattern = r"(?<!\w)" + re.escape(skill) + r"(?!\w)"
        if re.search(pattern, job_description_lower, re.IGNORECASE):
            required_skills.append(skill.lower())

    # Fallback/expand when user enters a short role title (e.g. "llm intern")
    # without listing explicit technical skills
    if len(required_skills) <= 1 and len(job_description_lower.split()) <= 6 and job_description_lower.strip():
        for keywords, fallback_skills in ROLE_SKILL_FALLBACKS:
            if any(kw in job_description_lower for kw in keywords):
                for s in fallback_skills:
                    if s not in required_skills:
                        required_skills.append(s)
                break

    matched_skills = [
        skill for skill in required_skills
        if skill in normalized_resume_skills
    ]

    missing_skills = [
        skill for skill in required_skills
        if skill not in normalized_resume_skills
    ]

    if required_skills:
        match_percentage = round(
            len(matched_skills) / len(required_skills) * 100
        )
    else:
        match_percentage = 0

    return {
        "match_percentage": match_percentage,
        "matched_skills": matched_skills,
        "missing_skills": missing_skills,
        "required_skills": required_skills
    }
