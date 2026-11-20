
import pymupdf
import re
from pathlib import Path


def extract_text_from_pdf(pdf_path):

    pdf_path = Path(pdf_path)

    # Check whether the PDF exists
    if not pdf_path.exists():
        raise FileNotFoundError(
            f"PDF file not found: {pdf_path}"
        )

    # Check file extension
    if pdf_path.suffix.lower() != ".pdf":
        raise ValueError("Please provide a PDF file.")

    doc = None

    try:
        # Open the PDF
        doc = pymupdf.open(pdf_path)

        if doc.is_encrypted:
            raise ValueError(
                "This PDF is password protected."
            )

        extracted_text = ""

        # Extract text from every page
        for page_number, page in enumerate(doc, start=1):

            page_text = page.get_text("text")

            print(f"Extracting page {page_number}...")

            extracted_text += page_text + "\n"

        # Clean unnecessary spaces and blank lines
        extracted_text = re.sub(
            r"[ \t]+", " ", extracted_text
        )

        extracted_text = re.sub(
            r"\n{3,}", "\n\n", extracted_text
        )

        extracted_text = extracted_text.strip()

        # Check whether text was extracted
        if not extracted_text:
            raise ValueError(
                "No readable text found in the PDF. "
                "It may be a scanned document requiring OCR."
            )

        return extracted_text

    finally:
        if doc is not None:
            doc.close()


def save_extracted_text(text, output_path):

    output_path = Path(output_path)

    output_path.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    output_path.write_text(
        text,
        encoding="utf-8"
    )

    print(f"Extracted text saved to: {output_path}")


if __name__ == "__main__":

    resume_path = "data/sample_resume.pdf"

    output_path = "data/extracted_resume.txt"

    try:
        text = extract_text_from_pdf(resume_path)

        print("\n========== EXTRACTED RESUME ==========\n")

        print(text)

        save_extracted_text(text, output_path)

        print("\nPDF extraction completed successfully!")

    except Exception as error:
        print(f"\nError: {error}")
