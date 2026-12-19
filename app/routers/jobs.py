from ..services.job_service import create_job,get_company_jobs,get_jobs


from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from ..database import get_db
from ..models import Job
from ..schemas import (
    JobResponse,
    JobCreate,
    JobWithCompanyResponse,
    JobRecommendationResponse
)
from ..services.recommendation_service import get_job_recommendations
from ..dependencies import get_current_user

router = APIRouter(
    prefix="",
    tags=["Jobs"]
)

# create job
@router.post(
    "/companies/{company_id}/jobs",
    response_model=JobResponse
)
def create_job_endpoint(
    company_id: int,
    job_data: JobCreate,
    db: Session = Depends(get_db),
    current_user: int = Depends(get_current_user)
):
    return create_job(company_id,job_data,db, current_user)

# get jobs
@router.get(
    "/companies/{company_id}/jobs",
    response_model=list[JobResponse]
)
def get_company_jobs_endpoint(
    company_id: int,
    db: Session = Depends(get_db),
    current_user: int = Depends(get_current_user)
):
    return get_company_jobs(company_id, db)

#retrive comapany any info while also want info fro job
@router.get("/jobs", response_model=list[JobWithCompanyResponse])
def get_jobs_endpoint(
    db: Session = Depends(get_db),
    current_user: int = Depends(get_current_user)):
    return get_jobs(db)

@router.get(
    "/jobs/recommendations",
    response_model=list[JobRecommendationResponse]
)
def get_job_recommendations_endpoint(
    db: Session = Depends(get_db),
    current_user: int = Depends(get_current_user)
):
    return get_job_recommendations(db, current_user)