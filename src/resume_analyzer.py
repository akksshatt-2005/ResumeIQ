
from job_matcher import match_job_description
from multi_job_comparator import compare_multiple_jobs
from resume_suggestions import generate_resume_suggestions
from resume_quality_checker import check_resume_quality
from job_role_recommender import recommend_job_roles
from resume_version_comparator import compare_resume_versions
from main import analyze_resume
from experience_education_extractor import extract_education_experience
from ats_scorer import calculate_ats_score


def generate_resume_analysis(
    resume_text,
    job_description="",
    job_descriptions=None,
    old_resume_text=None
):

    # Basic resume analysis
    basic_data = analyze_resume(resume_text)

    # Extract education and experience
    education_experience = extract_education_experience(resume_text)

    skills = basic_data["skills"]
    education = education_experience["education"]
    experience = education_experience["experience"]

    observations = []

    if skills:
        observations.append("Technical skills identified.")
    else:
        observations.append("No technical skills identified.")

    if education:
        observations.append("Education details found.")
    else:
        observations.append("Education details not found.")

    if experience:
        observations.append("Experience details found.")
    else:
        observations.append("Experience details not found.")

    # Prepare resume data
    resume_data = {
        "name": basic_data["resume_details"].get("name"),
        "email": basic_data["resume_details"].get("email"),
        "phone": basic_data["resume_details"].get("phone"),
        "education": education,
        "skills": skills,
        "experience": experience,
        "projects": basic_data["resume_details"].get("projects", []),
        "certifications": basic_data["resume_details"].get("certifications", [])
    }

    # ATS scoring
    ats_result = calculate_ats_score(
        resume_data,
        resume_text
    )

    # Single job description matching
    job_match = None

    if job_description and job_description.strip():
        job_match = match_job_description(
            skills,
            job_description
        )

    # Multiple job description comparison
    multi_job_comparison = compare_multiple_jobs(
        skills,
        job_descriptions or []
    )

    # Resume improvement suggestions
    suggestions = generate_resume_suggestions(
        resume_data,
        job_match
    )

    # Resume quality checker
    quality_result = check_resume_quality(
        resume_text,
        resume_data
    )

    # Job role recommendations
    job_role_recommendations = recommend_job_roles(skills)

    # Resume version comparison
    version_comparison = None

    if old_resume_text and old_resume_text.strip():

        version_comparison = compare_resume_versions(
            old_resume_text,
            resume_text
        )

    # Final report
    report = {
        "resume_details": basic_data["resume_details"],
        "skills": skills,
        "skill_count": len(skills),
        "education": education,
        "experience": experience,
        "observations": observations,
        "ats_score": ats_result["total_score"],
        "ats_breakdown": ats_result["breakdown"],
        "job_description": job_description.strip() if job_description else "",
        "job_match": job_match,
        "multi_job_comparison": multi_job_comparison,
        "suggestions": suggestions,
        "quality_result": quality_result,
        "job_role_recommendations": job_role_recommendations,
        "resume_version_comparison": version_comparison
    }

    return report
