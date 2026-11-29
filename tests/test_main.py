
import sys
from pathlib import Path

sys.path.insert(
    0,
    str(Path(__file__).resolve().parents[1] / "src")
)

from main import analyze_resume


def test_analyze_resume():

    resume = """
    Name: Alex Morgan
    Email: alex@example.com
    Phone: 9876543210

    Education:
    B.Tech CSE AI/ML

    Skills:
    Python, SQL, Java, Machine Learning
    """

    result = analyze_resume(resume)

    assert "resume_details" in result
    assert "skills" in result

    assert "Python" in result["skills"]
    assert "SQL" in result["skills"]

    print("ResumeIQ integration test passed!")


if __name__ == "__main__":
    test_analyze_resume()
