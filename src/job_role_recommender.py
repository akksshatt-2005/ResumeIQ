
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
        ],

        "Full-Stack Developer": [
            "javascript", "typescript", "react", "node.js",
            "express.js", "postgresql", "mongodb", "git",
            "html", "css", "tailwind css"
        ],

        "Frontend Developer": [
            "html", "css", "javascript", "typescript",
            "react", "vue", "angular", "next.js",
            "tailwind css", "bootstrap", "figma"
        ],

        "Backend Developer": [
            "python", "node.js", "express.js", "java",
            "sql", "postgresql", "mongodb", "redis",
            "rest", "docker", "git"
        ],

        "DevOps Engineer": [
            "linux", "docker", "kubernetes", "aws",
            "azure", "gcp", "jenkins", "terraform",
            "ansible", "bash", "git"
        ],

        "Mobile App Developer": [
            "kotlin", "swift", "react", "javascript",
            "typescript", "firebase", "git"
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

    return recommendations[:5]
