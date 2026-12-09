
import requests


from math import sqrt
from typing import Sequence


def cosine_similarity(
    vector_a: Sequence[float],
    vector_b: Sequence[float]
) -> float:
    """
    Calculate cosine similarity between two vectors.
    """

    # Both vectors must have the same dimensions
    if len(vector_a) != len(vector_b):
        raise ValueError("Vectors must have the same dimensions")

    if len(vector_a) == 0:
        raise ValueError("Vectors cannot be empty")

    # Calculate dot product
    dot_product = sum(
        a * b for a, b in zip(vector_a, vector_b)
    )

    # Calculate magnitude of each vector
    magnitude_a = sqrt(sum(a * a for a in vector_a))
    magnitude_b = sqrt(sum(b * b for b in vector_b))

    # Prevent division by zero
    if magnitude_a == 0 or magnitude_b == 0:
        raise ValueError("Zero vectors cannot be compared")

    # Calculate cosine similarity
    similarity = dot_product / (magnitude_a * magnitude_b)

    return similarity


OLLAMA_EMBED_URL = "http://localhost:11434/api/embed"
EMBEDDING_MODEL = "nomic-embed-text"


def generate_embedding(text: str) -> list[float]:
    """
    Convert text into a numerical embedding using Ollama.
    """

    if not text or not text.strip():
        raise ValueError("Text cannot be empty")

    payload = {
        "model": EMBEDDING_MODEL,
        "input": text
    }

    response = requests.post(
        OLLAMA_EMBED_URL,
        json=payload,
        timeout=60
    )

    response.raise_for_status()

    result = response.json()

    embedding = result["embeddings"][0]

    return embedding

SEMANTIC_MATCH_THRESHOLD = 0.80


def compare_skills(
    user_skill: str,
    required_skill: str
) -> dict:
    """
    Compare two skills using semantic similarity.
    """

    user_embedding = generate_embedding(user_skill)
    required_embedding = generate_embedding(required_skill)

    score = cosine_similarity(
        user_embedding,
        required_embedding
    )

    return {
        "user_skill": user_skill,
        "required_skill": required_skill,
        "similarity": round(score, 4),
        "is_match": score >= SEMANTIC_MATCH_THRESHOLD
    }

def match_skill_lists(
    user_skills: list[str],
    required_skills: list[str]
) -> dict:
    """
    Match a user's skills against job requirements.

    Exact matches are prioritized.
    Remaining skills are compared semantically.
    Each user skill can be assigned only once.
    """

    # Remove empty values and duplicate skills
    user_skills = list(dict.fromkeys(
        skill.strip() for skill in user_skills if skill and skill.strip()
    ))

    required_skills = list(dict.fromkeys(
        skill.strip() for skill in required_skills
        if skill and skill.strip()
    ))

    # Track which user skills and requirements are already matched
    used_user_skills = set()
    matched_requirements = set()

    exact_matches = []
    semantic_matches = []

    # STEP 1: Exact matching
    user_skill_map = {
        skill.casefold(): skill for skill in user_skills
    }

    for index, required_skill in enumerate(required_skills):
        normalized = required_skill.casefold()

        if normalized in user_skill_map:
            user_skill = user_skill_map[normalized]

            used_user_skills.add(user_skill)
            matched_requirements.add(index)

            exact_matches.append({
                "user_skill": user_skill,
                "required_skill": required_skill,
                "similarity": 1.0
            })

    # STEP 2: Generate embeddings for unmatched skills
    remaining_user_skills = [
        skill for skill in user_skills
        if skill not in used_user_skills
    ]

    remaining_requirements = [
        (index, skill)
        for index, skill in enumerate(required_skills)
        if index not in matched_requirements
    ]

    embeddings = {}

    for skill in remaining_user_skills:
        embeddings[skill] = generate_embedding(skill)

    for _, skill in remaining_requirements:
        if skill not in embeddings:
            embeddings[skill] = generate_embedding(skill)

    # STEP 3: Calculate semantic similarities
    candidates = []

    for user_skill in remaining_user_skills:
        for index, required_skill in remaining_requirements:

            score = cosine_similarity(
                embeddings[user_skill],
                embeddings[required_skill]
            )

            if score >= SEMANTIC_MATCH_THRESHOLD:
                candidates.append({
                    "user_skill": user_skill,
                    "required_skill": required_skill,
                    "requirement_index": index,
                    "similarity": score
                })

    # STEP 4: Assign highest-scoring pairs first
    candidates.sort(
        key=lambda item: item["similarity"],
        reverse=True
    )

    for candidate in candidates:
        user_skill = candidate["user_skill"]
        requirement_index = candidate["requirement_index"]

        if user_skill in used_user_skills:
            continue

        if requirement_index in matched_requirements:
            continue

        used_user_skills.add(user_skill)
        matched_requirements.add(requirement_index)

        semantic_matches.append({
            "user_skill": user_skill,
            "required_skill": candidate["required_skill"],
            "similarity": round(candidate["similarity"], 4)
        })

    # STEP 5: Identify missing requirements
    missing_skills = [
        skill
        for index, skill in enumerate(required_skills)
        if index not in matched_requirements
    ]

    matched_skills = [
        skill
        for index, skill in enumerate(required_skills)
        if index in matched_requirements
    ]

    # STEP 6: Calculate hybrid score
    total_required = len(required_skills)

    if total_required:
        total_score = (
            len(exact_matches)
            + sum(item["similarity"] for item in semantic_matches)
        )

        match_score = (total_score / total_required) * 100
    else:
        match_score = 0

    return {
        "match_score": round(match_score, 2),
        "matched_skills": matched_skills,
        "missing_skills": missing_skills,
        "exact_matches": exact_matches,
        "semantic_matches": semantic_matches
    }
