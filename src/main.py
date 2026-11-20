
from resume_parser import parse_resume
from skill_extractor import extract_skills


def analyze_resume(resume_text):

    # Extract resume information
    parsed_data = parse_resume(resume_text)

    # Extract technical skills
    skills = extract_skills(resume_text)

    # Combine both results
    result = {
        "resume_details": parsed_data,
        "skills": skills
    }

    return result
