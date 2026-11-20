
def generate_resume_suggestions(resume_data, job_match=None):

    suggestions = []

    # Check contact information
    if not resume_data.get("name"):
        suggestions.append(
            "Add your full name to your resume."
        )

    if not resume_data.get("email"):
        suggestions.append(
            "Add a professional email address."
        )

    if not resume_data.get("phone"):
        suggestions.append(
            "Include your contact number."
        )

    # Check education
    if not resume_data.get("education"):
        suggestions.append(
            "Add your educational qualifications."
        )

    # Check technical skills
    skills = resume_data.get("skills", [])

    if len(skills) < 5:
        suggestions.append(
            "Add more relevant technical skills to strengthen your resume."
        )

    # Check projects
    if not resume_data.get("projects"):
        suggestions.append(
            "Add academic or personal projects to demonstrate practical skills."
        )

    # Check experience
    if not resume_data.get("experience"):
        suggestions.append(
            "Consider adding internship, volunteering or relevant practical experience."
        )

    # Check certifications
    if not resume_data.get("certifications"):
        suggestions.append(
            "Add relevant certifications to showcase your learning."
        )

    # Job-specific suggestions
    if job_match:
        missing_skills = job_match.get("missing_skills", [])

        if missing_skills:
            suggestions.append(
                "Consider learning and honestly highlighting these job-related skills: "
                + ", ".join(missing_skills)
            )

    if not suggestions:
        suggestions.append(
            "Your resume covers the basic checks. Keep updating it with relevant achievements."
        )

    return suggestions
