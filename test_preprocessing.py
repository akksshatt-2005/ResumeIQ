
from pathlib import Path

from src.pdf_parser import extract_text_from_pdf
from src.preprocessing import preprocess_resume


# Read our sample PDF
resume_text = extract_text_from_pdf(
    "data/sample_resume.pdf"
)

# Preprocess extracted text
cleaned_text = preprocess_resume(resume_text)

# Display results
print("\n========== ORIGINAL TEXT ==========\n")
print(resume_text)

print("\n========== CLEANED TEXT ==========\n")
print(cleaned_text)

# Save cleaned text
output_path = Path("data/cleaned_resume.txt")

output_path.write_text(
    cleaned_text,
    encoding="utf-8"
)

print("\nPreprocessing completed successfully!")


