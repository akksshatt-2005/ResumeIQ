
import base64
import os
import sys
import tempfile
import uuid

from flask import (
    Flask,
    jsonify,
    render_template,
    request,
    send_file,
    url_for
)

from werkzeug.utils import secure_filename

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

sys.path.insert(0, os.path.join(BASE_DIR, "src"))

from file_reader import read_resume_file
from job_matcher import match_job_description
from resume_analyzer import generate_resume_analysis
from pdf_report_generator import generate_pdf_report


app = Flask(__name__)

ALLOWED_EXTENSIONS = {"pdf", "docx", "txt"}

REPORT_DIR = os.path.join(tempfile.gettempdir(), "resumeiq_reports")
os.makedirs(REPORT_DIR, exist_ok=True)

generated_reports = {}


@app.route("/")
def home():
    return render_template("index.html")


@app.route("/upload", methods=["POST"])
def upload_resume():

    if "resume" not in request.files:
        return render_template(
            "index.html",
            message="Please select a resume file."
        )

    file = request.files["resume"]

    if file.filename == "":
        return render_template(
            "index.html",
            message="No file selected."
        )

    filename = secure_filename(file.filename)

    if "." not in filename:
        return render_template(
            "index.html",
            message="Invalid file format."
        )

    extension = filename.rsplit(".", 1)[-1].lower()

    if extension not in ALLOWED_EXTENSIONS:
        return render_template(
            "index.html",
            message="Please upload a PDF, DOCX or TXT file."
        )

    temp_path = None

    try:

        # Save uploaded resume temporarily
        with tempfile.NamedTemporaryFile(
            suffix="." + extension,
            delete=False
        ) as temp_file:

            temp_path = temp_file.name
            file.save(temp_path)

        # Extract resume text
        resume_text = read_resume_file(temp_path)

        if not resume_text or not resume_text.strip():
            return render_template(
                "index.html",
                message="The uploaded resume contains no readable text."
            )

        # Read single job description
        job_description = request.form.get(
            "job_description", ""
        )

        # Read up to three job descriptions
        job_descriptions = [
            request.form.get("job_description_1", ""),
            request.form.get("job_description_2", ""),
            request.form.get("job_description_3", "")
        ]

        # Generate resume analysis
        report = generate_resume_analysis(
            resume_text,
            job_description,
            job_descriptions
        )

        # Generate downloadable PDF report
        report_id = str(uuid.uuid4())
        os.makedirs(REPORT_DIR, exist_ok=True)

        pdf_path = os.path.join(
            REPORT_DIR,
            f"ResumeIQ_Report_{report_id}.pdf"
        )

        generate_pdf_report(
            report,
            pdf_path
        )

        with open(pdf_path, "rb") as pdf_file:
            pdf_base64 = base64.b64encode(pdf_file.read()).decode("ascii")

        if os.environ.get("VERCEL"):
            if os.path.exists(pdf_path):
                os.remove(pdf_path)
        else:
            generated_reports[report_id] = pdf_path

        return render_template(
            "index.html",
            message=f"Analysis completed for {filename}",
            report=report,
            pdf_base64=pdf_base64,
            download_url=url_for(
                "download_report",
                report_id=report_id
            )
        )

    except Exception as error:

        print("Resume analysis error:", error)

        return render_template(
            "index.html",
            message=(
                "Something went wrong while analysing the resume. "
                "Please try another file."
            )
        )

    finally:

        if temp_path and os.path.exists(temp_path):
            os.remove(temp_path)


@app.route("/api/match-job", methods=["POST"])
def api_match_job():
    payload = request.get_json(silent=True) or {}
    skills = payload.get("skills") or []
    job_descriptions = payload.get("job_descriptions") or []

    combined_jd = "\n".join(
        str(jd).strip() for jd in job_descriptions if str(jd).strip()
    )

    if not combined_jd:
        return jsonify({
            "match_percentage": 0,
            "matched_skills": [],
            "missing_skills": [],
            "required_skills": []
        })

    result = match_job_description(skills, combined_jd)
    return jsonify(result)


@app.route("/download/<report_id>")
def download_report(report_id):

    pdf_path = generated_reports.get(report_id)

    if not pdf_path or not os.path.exists(pdf_path):
        return "Report not found. Please analyse your resume again.", 404

    return send_file(
        pdf_path,
        as_attachment=True,
        download_name="ResumeIQ_Analysis_Report.pdf",
        mimetype="application/pdf"
    )


if __name__ == "__main__":
    app.run(debug=True, port=5001)
