
def calculate_ats_score(resume_data, resume_text=""):

    breakdown = {}

    # 1. Contact information: 15 marks
    contact_score = 0

    if resume_data.get("name"):
        contact_score += 5

    if resume_data.get("email"):
        contact_score += 5

    if resume_data.get("phone"):
        contact_score += 5

    breakdown["Contact Information"] = {
        "score": contact_score,
        "max_score": 15
    }

    # 2. Education: 15 marks
    education = resume_data.get("education", [])

    education_score = 15 if education else 0

    breakdown["Education"] = {
        "score": education_score,
        "max_score": 15
    }

    # 3. Skills: 20 marks
    skills = resume_data.get("skills", [])

    if isinstance(skills, str):
        skills = [skills]

    skill_count = len(skills)

    if skill_count >= 5:
        skills_score = 20
    elif skill_count >= 3:
        skills_score = 15
    elif skill_count >= 1:
        skills_score = 10
    else:
        skills_score = 0

    breakdown["Skills"] = {
        "score": skills_score,
        "max_score": 20
    }

    # 4. Experience: 20 marks
    experience = resume_data.get("experience", [])

    experience_score = 20 if experience else 0

    breakdown["Experience"] = {
        "score": experience_score,
        "max_score": 20
    }

    # 5. Projects: 15 marks
    projects = resume_data.get("projects", [])

    projects_score = 15 if projects else 0

    breakdown["Projects"] = {
        "score": projects_score,
        "max_score": 15
    }

    # 6. Certifications: 10 marks
    certifications = resume_data.get("certifications", [])

    certifications_score = 10 if certifications else 0

    breakdown["Certifications"] = {
        "score": certifications_score,
        "max_score": 10
    }

    # 7. Resume completeness: 5 marks
    word_count = len(resume_text.split())

    if word_count >= 150:
        completeness_score = 5
    elif word_count >= 80:
        completeness_score = 3
    elif word_count >= 40:
        completeness_score = 1
    else:
        completeness_score = 0

    breakdown["Resume Completeness"] = {
        "score": completeness_score,
        "max_score": 5
    }

    # Calculate final score
    total_score = sum(
        item["score"] for item in breakdown.values()
    )

    return {
        "total_score": total_score,
        "max_score": 100,
        "breakdown": breakdown
    }
