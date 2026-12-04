
import requests
import json

OLLAMA_URL = "http://localhost:11434/api/chat"
MODEL_NAME = "qwen3:8b"

# Only standardizes different spellings of the same skill.
SKILL_ALIASES = {
    "fast api": "FastAPI",
    "fastapi": "FastAPI",
    "lang chain": "LangChain",
    "langchain": "LangChain",
    "postgres": "PostgreSQL",
    "postgresql": "PostgreSQL",
    "rest apis": "REST API",
    "rest api": "REST API",
    "js": "JavaScript",
    "ci/cd workflows": "CI/CD",
    "ci/cd": "CI/CD",
}

VALID_TYPES = {
    "technology",
    "technical_competency",
    "generic_category",
}


def normalize_skills(skills: list[dict]) -> list[str]:
    normalized = []
    seen = set()

    for item in skills:
        if item.get("type") not in {"technology", "technical_competency"}:
            continue

        name = item.get("name", "").strip()

        if not name:
            continue

        canonical_name = SKILL_ALIASES.get(
            name.casefold(), name
        )

        key = canonical_name.casefold()

        if key not in seen:
            normalized.append(canonical_name)
            seen.add(key)

    return normalized


def extract_skills(description: str) -> list[str]:
    if not description or not description.strip():
        return []

    prompt = f"""
You are a technical skill extraction system.

Extract technical skills ONLY from the job description below.

Classify every extracted term into one of these types:

1. technology:
   Specific programming languages, frameworks, libraries,
   databases, developer tools, platforms, and technologies.
   Examples: Python, FastAPI, PostgreSQL, Docker, React.

2. technical_competency:
   Specific technical concepts or engineering competencies
   explicitly mentioned in the description.
   Examples: RAG, CI/CD, data pipelines, distributed systems,vector databases.

3. generic_category:
   Broad categories that do not identify a specific technology
   or meaningful technical competency.
   Examples: APIs, databases, cloud infrastructure,
   analytics tools, key-value stores, blob storage.

IMPORTANT RULES:
- Extract only terms supported by the job description.
- Never invent technologies or infer specific tools.
- Do not convert a broad category into a specific technology.
- Do not extract soft skills, responsibilities, or job titles.
- Exclude generic categories from the final useful skill list
  by classifying them as generic_category.
- Do not classify every technical phrase as a skill.
- Return an empty skills array if no valid technical skills exist.
- Return valid JSON only.

Job description:
{description}
"""

    payload = {
        "model": MODEL_NAME,
        "messages": [
            {"role": "user", "content": prompt}
        ],
        "stream": False,
        "think": False,
        "format": {
            "type": "object",
            "properties": {
                "skills": {
                    "type": "array",
                    "items": {
                        "type": "object",
                        "properties": {
                            "name": {"type": "string"},
                            "type": {
                                "type": "string",
                                "enum": [
                                    "technology",
                                    "technical_competency",
                                    "generic_category"
                                ]
                            }
                        },
                        "required": ["name", "type"]
                    }
                }
            },
            "required": ["skills"]
        }
    }

    response = requests.post(
        OLLAMA_URL,
        json=payload,
        timeout=120
    )

    response.raise_for_status()

    result = response.json()
    content = result["message"]["content"]
    extracted_data = json.loads(content)

    return normalize_skills(extracted_data["skills"])
