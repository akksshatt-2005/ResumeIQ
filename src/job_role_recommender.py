
def recommend_job_roles(resume_skills):

    skill_roles = {
        "AI/ML Engineer": [
            "python", "machine learning", "deep learning",
            "tensorflow", "pytorch", "scikit-learn",
            "numpy", "pandas", "nlp"
        ],

        "Data Analyst": [
            "python", "sql", "excel", "power bi",
            "tableau", "pandas", "numpy", "data science"
        ],

        "Web Developer": [
            "html", "css", "javascript", "python",
            "flask", "django"
        ],

        "Software Developer": [
            "python", "java", "c++", "javascript",
            "sql", "git"
        ],

        "Data Scientist": [
            "python", "sql", "machine learning",
            "data science", "pandas", "numpy",
            "scikit-learn"
        ]
    }

    normalized_skills = [
        skill.lower().strip()
        for skill in resume_skills
    ]

    recommendations = []

    for role, required_skills in skill_roles.items():

        matched_skills = [
            skill for skill in required_skills
            if skill in normalized_skills
        ]

        if matched_skills:

            match_percentage = round(
                len(matched_skills) / len(required_skills) * 100
            )

            recommendations.append({
                "role": role,
                "match_percentage": match_percentage,
                "matched_skills": matched_skills
            })

    recommendations.sort(
        key=lambda item: item["match_percentage"],
        reverse=True
    )

    return recommendations[:3]
