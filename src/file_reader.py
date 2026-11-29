
from pathlib import Path
from pypdf import PdfReader
from docx import Document


def read_resume_file(file_path):

    path = Path(file_path)

    # Check whether file exists
    if not path.exists():
        raise FileNotFoundError("Resume file not found.")

    # Read PDF
    if path.suffix.lower() == ".pdf":
        text = ""
        try:
            reader = PdfReader(str(path))
            for page in reader.pages:
                text += page.extract_text() or ""
        except Exception:
            text = ""

        if not text.strip():
            from pdf_parser import extract_text_from_pdf
            text = extract_text_from_pdf(path)

        return text

    # Read DOCX
    elif path.suffix.lower() == ".docx":
        document = Document(str(path))

        text = ""
        for paragraph in document.paragraphs:
            text += paragraph.text + "\n"

        return text

    # Read TXT
    elif path.suffix.lower() == ".txt":
        return path.read_text(encoding="utf-8", errors="replace")

    # Unsupported file
    else:
        raise ValueError("Unsupported file format. Use PDF, DOCX or TXT.")
