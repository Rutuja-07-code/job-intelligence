
from pprint import pprint

from app.services.matching_service import match_skill_lists


user_skills = [
    "Python",
    "FastAPI",
    "PostgreSQL",
    "Docker"
]

required_skills = [
    "Python programming",
    "Postgres database",
    "AWS",
    "Docker"
]

result = match_skill_lists(
    user_skills,
    required_skills
)

pprint(result)
