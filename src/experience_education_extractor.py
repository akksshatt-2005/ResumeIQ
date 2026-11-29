
import re


EDUCATION_HEADINGS = [
    "education",
    "academic background",
    "academic qualifications",
    "academic qualification",
    "qualifications",
    "educational background",
    "educational qualifications",
    "academics"
]

EXPERIENCE_HEADINGS = [
    "experience",
    "work experience",
    "professional experience",
    "employment history",
    "work history",
    "career history",
    "internships",
    "internship",
    "internship experience",
    "professional background",
    "relevant experience"
]

ALL_HEADINGS = EDUCATION_HEADINGS + EXPERIENCE_HEADINGS + [
    "skills",
    "technical skills",
    "core competencies",
    "key skills",
    "competencies",
    "technologies",
    "projects",
    "featured projects",
    "featured production projects",
    "key projects",
    "academic projects",
    "personal projects",
    "certifications",
    "certificates",
    "courses",
    "training",
    "achievements",
    "awards",
    "summary",
    "professional summary",
    "career summary",
    "objective",
    "career objective",
    "personal details",
    "personal information",
    "contact",
    "contact information",
    "contact details",
    "references",
    "hobbies",
    "interests",
    "languages",
    "websites, portfolios, profiles",
    "links",
    "portfolio",
    "publications",
    "volunteer",
    "volunteer experience"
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

        heading = re.sub(r"[:\s]+$", "", line).lower().strip(" :.-•|")

        if heading in EDUCATION_HEADINGS:
            current_section = "education"

        elif heading in EXPERIENCE_HEADINGS:
            current_section = "experience"

        elif heading in ALL_HEADINGS:
            current_section = None

        elif current_section:
            result[current_section].append(line)

    return result
