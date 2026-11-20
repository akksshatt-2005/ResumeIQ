
from pathlib import Path
from src.resume_parser import parse_resume

# Read previously extracted resume text
resume_path = Path("data/extracted_resume.txt")
resume_text = resume_path.read_text(encoding="utf-8")

# Extract structured information
resume_data = parse_resume(resume_text)

# Display results
print("\n========== STRUCTURED RESUME DATA ==========\n")

for key, value in resume_data.items():
    print(f"{key.upper()}: {value}")
