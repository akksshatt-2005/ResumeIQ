
import re


EDUCATION_HEADINGS = [
    "education",
    "academic background",
    "academic qualifications",
    "qualifications"
]

EXPERIENCE_HEADINGS = [
    "experience",
    "work experience",
    "professional experience",
    "employment history",
    "internships"
]

ALL_HEADINGS = EDUCATION_HEADINGS + EXPERIENCE_HEADINGS + [
    "skills",
    "projects",
    "certifications",
    "summary",
    "objective",
    "personal details",
    "contact"
]


def extract_education_experience(text):

    result = {
        "education": [],
        "experience": []
    }

    current_section = None

    for line in text.splitlines():

        line = line.strip()

        if not line:
            continue

        heading = re.sub(r"[:\s]+$", "", line).lower()

        if heading in EDUCATION_HEADINGS:
            current_section = "education"

        elif heading in EXPERIENCE_HEADINGS:
            current_section = "experience"

        elif heading in ALL_HEADINGS:
            current_section = None

        elif current_section:
            result[current_section].append(line)

    return result
