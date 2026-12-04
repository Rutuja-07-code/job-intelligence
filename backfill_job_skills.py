
from app.database import SessionLocal
from app.models import Job, JobRequirement
from app.services.skill_extraction_service import extract_skills

db = SessionLocal()

try:
    jobs = db.query(Job).all()

    print(f"Found {len(jobs)} jobs")

    for job in jobs:
        print(f"\nProcessing: {job.title}")

        # Extract fresh skills using Ollama
        skills = extract_skills(job.description or "")

        print("New skills:", skills)

        # Remove old requirements for this job
        db.query(JobRequirement).filter(
            JobRequirement.job_id == job.id
        ).delete(synchronize_session=False)

        # Insert newly extracted skills
        for skill in skills:
            requirement = JobRequirement(
                job_id=job.id,
                skill_name=skill
            )
            db.add(requirement)

    # Save all changes together
    db.commit()

    print("\nAll job requirements updated successfully!")

except Exception as e:
    db.rollback()
    print("Error:", e)

finally:
    db.close()
