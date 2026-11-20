
import sys
from pathlib import Path

sys.path.insert(
    0,
    str(Path(__file__).resolve().parents[1] / "src")
)

from experience_education_extractor import (
    extract_education_experience
)


def test_education_experience():

    resume = """
    EDUCATION
    B.Tech CSE AI/ML
    JECRC University
    2025 - 2029

    WORK EXPERIENCE
    Python Developer Intern
    ABC Technologies
    June 2026 - August 2026

    SKILLS
    Python, SQL, Java
    """

    result = extract_education_experience(resume)

    assert "B.Tech CSE AI/ML" in result["education"]
    assert "JECRC University" in result["education"]

    assert "Python Developer Intern" in result["experience"]
    assert "ABC Technologies" in result["experience"]

    print("Education and Experience extraction test passed!")


if __name__ == "__main__":
    test_education_experience()
