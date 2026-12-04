
from app.services.skill_extraction_service import extract_skills

test_descriptions = [
    """
    We are looking for a Python backend developer.
    Required skills: Python, FastAPI, PostgreSQL, Docker,
    REST APIs and Git. Experience with teamwork is preferred.
    """,

    """
    We need an AI engineer with experience in RAG,
    LangChain, Python and vector databases.
    Knowledge of cloud infrastructure and analytics tools
    is also desirable.
    """,

    """
    The candidate should have experience building data pipelines,
    distributed systems and CI/CD workflows.
    Experience with JavaScript, React and MySQL is required.
    """
]

for index, description in enumerate(test_descriptions, start=1):
    print(f"\nTEST {index}")
    skills = extract_skills(description)
    print(skills)
