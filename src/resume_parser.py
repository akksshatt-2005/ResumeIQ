

import re

def extract_email(text):
    match = re.search(
        r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}",
        text
    )

    return match.group(0) if match else None


def extract_phone(text):
    match = re.search(
        r"(?<!\w)(?:\+?\d[\d\s().-]{7,}\d)(?!\w)",
        text
    )

    return match.group(0).strip() if match else None


def extract_name(text):
    lines = [line.strip() for line in text.splitlines() if line.strip()]

    if lines:
        first_line = lines[0]

        if not re.search(r"@|https?://|www\.", first_line, re.I):
            if not re.search(r"\d", first_line):
                return first_line

    return None
SECTION_ALIASES = {
    "education": [
        "education",
        "academic background",
        "academic qualification",
        "qualifications"
    ],
    "skills": [
        "skills",
        "technical skills",
        "core competencies",
        "key skills"
    ],
    "experience": [
        "experience",
        "work experience",
        "professional experience",
        "employment history"
    ],
    "projects": [
        "projects",
        "academic projects",
        "personal projects"
    ],
    "certifications": [
        "certifications",
        "certificates",
        "licenses"
    ]
}

def identify_section(line):
    heading = line.strip().lower()

    # Remove common heading punctuation
    heading = heading.strip(" :.-")

    for section, aliases in SECTION_ALIASES.items():
        if heading in aliases:
            return section

    return None
print(identify_section("Technical Skills"))
print(identify_section("Academic Background"))
print(identify_section("Hobbies"))

def extract_sections(resume_text):

    sections = {
        "education": [],
        "skills": [],
        "experience": [],
        "projects": [],
        "certifications": []
    }

    current_section = None

    for line in resume_text.splitlines():

        line = line.strip()

        if not line:
            continue

        detected_section = identify_section(line)

        if detected_section:
            current_section = detected_section
            continue

        if current_section:
            sections[current_section].append(line)

    return sections

def parse_resume(resume_text):

    sections = extract_sections(resume_text)

    resume_data = {
        "name": extract_name(resume_text),
        "email": extract_email(resume_text),
        "phone": extract_phone(resume_text),
        "education": sections["education"],
        "skills": sections["skills"],
        "experience": sections["experience"],
        "projects": sections["projects"],
        "certifications": sections["certifications"]
    }

    return resume_data

