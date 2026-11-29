
import re

SKILLS = [
    "Python",
    "Java",
    "C++",
    "C",
    "SQL",
    "HTML",
    "CSS",
    "JavaScript",
    "TypeScript",
    "Machine Learning",
    "Deep Learning",
    "Artificial Intelligence",
    "TensorFlow",
    "PyTorch",
    "Pandas",
    "NumPy",
    "Scikit-learn",
    "React",
    "Git",
    "GitHub",
    "Flask",
    "Django",
    "Excel",
    "Node.js",
    "Express.js",
    "MongoDB",
    "PostgreSQL",
    "MySQL",
    "Redis",
    "Docker",
    "Kubernetes",
    "AWS",
    "Azure",
    "GCP",
    "Linux",
    "Bash",
    "REST",
    "RESTful APIs",
    "GraphQL",
    "Tailwind CSS",
    "Bootstrap",
    "Vue",
    "Angular",
    "Next.js",
    "Vite",
    "Supabase",
    "Firebase",
    "Prisma",
    "Vercel",
    "Render",
    "Heroku",
    "Power BI",
    "Tableau",
    "NLP",
    "Data Science",
    "Figma",
    "Kotlin",
    "Swift",
    "Rust",
    "Go",
    "PHP",
    "Ruby",
    "R",
    "MATLAB",
    "Selenium",
    "Jenkins",
    "Terraform",
    "Ansible",
    "WebSockets",
    "Socket.io",
    "Razorpay",
    "Stripe",
    "LLM",
    "Prompt Engineering",
    "SFT",
    "RAG",
    "LangChain",
    "Hugging Face",
    "Fine-tuning",
    "Transformers",
    "CI/CD"
]


def extract_skills(text):
    found_skills = []

    for skill in SKILLS:
        pattern = r"(?<!\w)" + re.escape(skill) + r"(?!\w)"

        if re.search(pattern, text, re.IGNORECASE):
            found_skills.append(skill)

    return found_skills

