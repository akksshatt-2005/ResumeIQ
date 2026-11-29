
from job_matcher import match_job_description


def compare_multiple_jobs(resume_skills, job_descriptions):

    results = []

    for index, job_description in enumerate(job_descriptions, start=1):

        if not job_description or not job_description.strip():
            continue

        match_result = match_job_description(
            resume_skills,
            job_description
        )

        results.append({
            "job_number": index,
            "match_percentage": match_result["match_percentage"],
            "matched_skills": match_result["matched_skills"],
            "missing_skills": match_result["missing_skills"],
            "required_skills": match_result["required_skills"]
        })

    results.sort(
        key=lambda item: item["match_percentage"],
        reverse=True
    )

    for rank, result in enumerate(results, start=1):
        result["rank"] = rank

    return {
        "total_jobs_compared": len(results),
        "best_match": results[0] if results else None,
        "comparisons": results
    }
