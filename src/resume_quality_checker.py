
import re


def check_resume_quality(resume_text, resume_data):

    checks = []
    suggestions = []

    words = resume_text.split()

    # 1. Check resume length
    if 150 <= len(words) <= 1000:
        checks.append({
            "name": "Resume Length",
            "status": "Passed",
            "details": "Resume length looks appropriate."
        })
    else:
        checks.append({
            "name": "Resume Length",
            "status": "Needs Improvement",
            "details": f"Resume contains {len(words)} words."
        })
        suggestions.append(
            "Keep your resume concise and include relevant information."
        )

    # 2. Check contact details
    if resume_data.get("email") and resume_data.get("phone"):
        checks.append({
            "name": "Contact Information",
            "status": "Passed",
            "details": "Email and phone number are present."
        })
    else:
        checks.append({
            "name": "Contact Information",
            "status": "Needs Improvement",
            "details": "Email or phone number is missing."
        })
        suggestions.append(
            "Include your professional email and phone number."
        )

    # 3. Check education
    if resume_data.get("education"):
        checks.append({
            "name": "Education",
            "status": "Passed",
            "details": "Education details are present."
        })
    else:
        checks.append({
            "name": "Education",
            "status": "Needs Improvement",
            "details": "Education details are missing."
        })
        suggestions.append("Add your educational qualifications.")

    # 4. Check technical skills
    skills = resume_data.get("skills", [])

    if len(skills) >= 3:
        checks.append({
            "name": "Technical Skills",
            "status": "Passed",
            "details": f"{len(skills)} skills identified."
        })
    else:
        checks.append({
            "name": "Technical Skills",
            "status": "Needs Improvement",
            "details": "Add more relevant technical skills."
        })
        suggestions.append(
            "Include at least three relevant technical skills."
        )

    # 5. Check projects or experience
    if resume_data.get("projects") or resume_data.get("experience"):
        checks.append({
            "name": "Practical Experience",
            "status": "Passed",
            "details": "Projects or experience are present."
        })
    else:
        checks.append({
            "name": "Practical Experience",
            "status": "Needs Improvement",
            "details": "No projects or experience identified."
        })
        suggestions.append(
            "Add academic projects, internships or practical work."
        )

    # 6. Check bullet points
    bullet_points = re.findall(
        r"(?m)^\s*(?:[-•*]|\d+[.)])\s+\S+",
        resume_text
    )

    if len(bullet_points) >= 3:
        checks.append({
            "name": "Bullet Points",
            "status": "Passed",
            "details": f"{len(bullet_points)} bullet points identified."
        })
    else:
        checks.append({
            "name": "Bullet Points",
            "status": "Needs Improvement",
            "details": "Very few bullet points identified."
        })
        suggestions.append(
            "Use bullet points to make information easier to read."
        )

    # 7. Check action verbs
    action_verbs = [
        "developed", "created", "built", "designed",
        "implemented", "managed", "analyzed", "improved",
        "led", "tested", "organized", "achieved"
    ]

    found_verbs = [
        verb for verb in action_verbs
        if re.search(r"\b" + verb + r"\b", resume_text.lower())
    ]

    if len(found_verbs) >= 2:
        checks.append({
            "name": "Action Verbs",
            "status": "Passed",
            "details": "Strong action verbs were identified."
        })
    else:
        checks.append({
            "name": "Action Verbs",
            "status": "Needs Improvement",
            "details": "Add stronger action verbs."
        })
        suggestions.append(
            "Start achievement statements with action verbs "
            "such as Developed, Created or Implemented."
        )

    passed = sum(
        1 for check in checks
        if check["status"] == "Passed"
    )

    quality_score = round(
        (passed / len(checks)) * 100
    )

    if not suggestions:
        suggestions.append(
            "Your resume passed all basic quality checks. "
            "Continue improving it with measurable achievements."
        )

    return {
        "quality_score": quality_score,
        "checks": checks,
        "suggestions": suggestions
    }
