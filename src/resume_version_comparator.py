
from main import analyze_resume


def compare_resume_versions(old_resume_text, new_resume_text):

    old_analysis = analyze_resume(old_resume_text)
    new_analysis = analyze_resume(new_resume_text)

    old_skills = set(
        skill.lower().strip()
        for skill in old_analysis.get("skills", [])
    )

    new_skills = set(
        skill.lower().strip()
        for skill in new_analysis.get("skills", [])
    )

    added_skills = sorted(new_skills - old_skills)
    removed_skills = sorted(old_skills - new_skills)

    old_word_count = len(old_resume_text.split())
    new_word_count = len(new_resume_text.split())

    return {
        "old_skill_count": len(old_skills),
        "new_skill_count": len(new_skills),
        "added_skills": added_skills,
        "removed_skills": removed_skills,
        "old_word_count": old_word_count,
        "new_word_count": new_word_count,
        "word_count_change": new_word_count - old_word_count,
        "total_skills_gained": len(added_skills)
    }
