
import re

def match_job_description(resume_skills, job_description):

    job_description = job_description.lower()

    resume_skills = [
        skill.lower() for skill in resume_skills
    ]

    all_skills = [
        "python", "c++", "java", "html", "css",
        "javascript", "sql", "machine learning",
        "deep learning", "data science",
        "flask", "django", "tensorflow",
        "pytorch", "git", "github", "excel",
        "power bi", "tableau", "pandas",
        "numpy", "scikit-learn", "nlp"
    ]

    required_skills = []

    for skill in all_skills:
        pattern = r"\b" + re.escape(skill) + r"\b"

        if re.search(pattern, job_description):
            required_skills.append(skill)

    matched_skills = [
        skill for skill in required_skills
        if skill in resume_skills
    ]

    missing_skills = [
        skill for skill in required_skills
        if skill not in resume_skills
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
