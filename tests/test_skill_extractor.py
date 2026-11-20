
from src.skill_extractor import extract_skills


def test_extract_skills():
    text = """
    I know Python, Java, SQL,
    Machine Learning and TensorFlow.
    """

    skills = extract_skills(text)

    assert "Python" in skills
    assert "Java" in skills
    assert "SQL" in skills
    assert "Machine Learning" in skills
    assert "TensorFlow" in skills

    print("Skill extraction test passed!")


if __name__ == "__main__":
    test_extract_skills()
