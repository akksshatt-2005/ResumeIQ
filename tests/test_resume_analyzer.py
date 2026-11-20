
import sys
from pathlib import Path

sys.path.insert(
    0,
    str(Path(__file__).resolve().parents[1] / "src")
)

from resume_analyzer import generate_resume_analysis


def test_resume_analyzer():

    resume = """
    EDUCATION
    B.Tech CSE AI/ML
    JECRC University

    EXPERIENCE
    Python Developer Intern
    ABC Technologies

    SKILLS
    Python, SQL, Java
    """

    result = generate_resume_analysis(resume)

    assert "skills" in result
    assert "skill_count" in result
    assert "education" in result
    assert "experience" in result
    assert "observations" in result

    assert result["skill_count"] == len(result["skills"])
    assert "B.Tech CSE AI/ML" in result["education"]
    assert "Python Developer Intern" in result["experience"]

    print("Resume Analyzer test passed!")


if __name__ == "__main__":
    test_resume_analyzer()
