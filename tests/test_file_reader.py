
import sys
from pathlib import Path
import tempfile

sys.path.insert(
    0,
    str(Path(__file__).resolve().parents[1] / "src")
)

from file_reader import read_resume_file


def test_file_reader():

    with tempfile.TemporaryDirectory() as folder:

        # Test TXT file
        file_path = Path(folder) / "resume.txt"
        file_path.write_text(
            "Alex Morgan\nPython Developer\nSkills: Python, SQL",
            encoding="utf-8"
        )

        result = read_resume_file(file_path)

        assert "Alex Morgan" in result
        assert "Python" in result

        # Test unsupported file
        invalid_file = Path(folder) / "resume.jpg"
        invalid_file.write_text("sample")

        try:
            read_resume_file(invalid_file)
            assert False, "Expected ValueError"
        except ValueError:
            pass

        # Test missing file
        missing_file = Path(folder) / "missing.txt"

        try:
            read_resume_file(missing_file)
            assert False, "Expected FileNotFoundError"
        except FileNotFoundError:
            pass

    print("File Reader test passed!")


if __name__ == "__main__":
    test_file_reader()
