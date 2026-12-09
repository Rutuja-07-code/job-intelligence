from fastapi import HTTPException
from sqlalchemy.orm import Session

from ..models import Profile, Skill, Job
from .matching_service import match_skill_lists

def get_job_recommendations(db: Session, user_id: int):

    # 1. Get user's profile
    profile = db.query(Profile).filter(
        Profile.user_id == user_id
    ).first()

    if not profile:
        raise HTTPException(
            status_code=404,
            detail="User profile not found"
        )

    # 2. Get user's skills
    user_skills = db.query(Skill).filter(
        Skill.profile_id == profile.id
    ).all()

    if not user_skills:
        raise HTTPException(
            status_code=400,
            detail="Please add skills to your profile first"
        )

    # Convert database Skill objects into a list of strings
    user_skill_names = [
        skill.name for skill in user_skills
    ]

    # 3. Get jobs belonging to this user
    jobs = db.query(Job).filter(
        Job.user_id == user_id
    ).all()

    recommendations = []

    # 4. Compare user skills with each job
    for job in jobs:

        required_skills = [
            requirement.skill_name
            for requirement in job.requirements
        ]
        # Delegate matching to matching_service.py
        match_result = match_skill_lists(
            user_skills=user_skill_names,
            required_skills=required_skills
        )
        
        # 5. Store recommendation
        recommendations.append({
            "job_id": job.id,
            "job_title": job.title,
            "company_name": job.company.name,
            "location": job.location,
            "match_score": match_result["match_score"],
            "matched_skills": match_result["matched_skills"],
            "missing_skills": match_result["missing_skills"]
        })

    # 6. Rank jobs from highest score to lowest
    recommendations.sort(
        key=lambda item: item["match_score"],
        reverse=True
    )

    return recommendations