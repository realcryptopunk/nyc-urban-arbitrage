"""
Agents API router for managing scraper and analysis agents.
"""

from typing import List, Optional
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query, status, BackgroundTasks
from sqlalchemy.orm import Session
from sqlalchemy import func, desc

from ..database import get_db
from ..models import AgentJob, AgentStatus as JobStatus
from ..schemas import AgentJobCreate, AgentJobResponse, AgentStatus


router = APIRouter()


# Available agents
AVAILABLE_AGENTS = {
    "beagle": {
        "name": "beagle",
        "description": "Data scraping and collection agent",
        "job_types": ["pluto_load", "acris_scrape", "dob_violations", "hpd_violations", "geocode"]
    },
    "underwriter": {
        "name": "underwriter", 
        "description": "Financial analysis and underwriting agent",
        "job_types": ["analyze_property", "analyze_strategy", "bulk_analysis"]
    },
    "specter": {
        "name": "specter",
        "description": "Computer vision analysis agent",
        "job_types": ["street_view_analysis", "property_condition"]
    }
}


@router.get("/status", response_model=List[AgentStatus])
async def get_agents_status(db: Session = Depends(get_db)):
    """
    Get status of all agents.
    """
    from datetime import datetime, timedelta
    
    statuses = []
    
    for agent_name, agent_info in AVAILABLE_AGENTS.items():
        # Count active jobs
        active_jobs = db.query(AgentJob).filter(
            AgentJob.agent_name == agent_name,
            AgentJob.status.in_([JobStatus.PENDING, JobStatus.RUNNING])
        ).count()
        
        # Count completed jobs in last 24h
        yesterday = datetime.utcnow() - timedelta(days=1)
        completed_jobs_24h = db.query(AgentJob).filter(
            AgentJob.agent_name == agent_name,
            AgentJob.status == JobStatus.COMPLETED,
            AgentJob.completed_at >= yesterday
        ).count()
        
        # Get last activity
        last_job = db.query(AgentJob).filter(
            AgentJob.agent_name == agent_name
        ).order_by(desc(AgentJob.created_at)).first()
        
        status = AgentStatus(
            agent_name=agent_name,
            status="active" if active_jobs > 0 else "idle",
            active_jobs=active_jobs,
            completed_jobs_24h=completed_jobs_24h,
            last_activity=last_job.created_at if last_job else None
        )
        
        statuses.append(status)
    
    return statuses


@router.post("/{agent_name}/start", response_model=AgentJobResponse)
async def start_agent(
    agent_name: str,
    job_data: AgentJobCreate,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db)
):
    """
    Start an agent job.
    """
    if agent_name not in AVAILABLE_AGENTS:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Agent '{agent_name}' not found"
        )
    
    agent_info = AVAILABLE_AGENTS[agent_name]
    if job_data.job_type not in agent_info["job_types"]:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Job type '{job_data.job_type}' not supported by agent '{agent_name}'"
        )
    
    # Create job record
    job_dict = job_data.model_dump()
    job_dict["agent_name"] = agent_name
    job = AgentJob(**job_dict)
    
    db.add(job)
    db.commit()
    db.refresh(job)
    
    # Start job in background
    background_tasks.add_task(run_agent_job, job.id, db)
    
    return job


@router.post("/{agent_name}/stop")
async def stop_agent(
    agent_name: str,
    job_id: Optional[UUID] = Query(None, description="Specific job ID to stop"),
    db: Session = Depends(get_db)
):
    """
    Stop an agent or specific job.
    """
    if agent_name not in AVAILABLE_AGENTS:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Agent '{agent_name}' not found"
        )
    
    # Build query
    query = db.query(AgentJob).filter(
        AgentJob.agent_name == agent_name,
        AgentJob.status.in_([JobStatus.PENDING, JobStatus.RUNNING])
    )
    
    if job_id:
        query = query.filter(AgentJob.id == job_id)
    
    jobs = query.all()
    
    if not jobs:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="No running jobs found"
        )
    
    # Cancel jobs
    for job in jobs:
        job.status = JobStatus.CANCELLED
        if not job.completed_at:
            from datetime import datetime
            job.completed_at = datetime.utcnow()
    
    db.commit()
    
    return {"message": f"Stopped {len(jobs)} job(s)"}


@router.get("/jobs", response_model=List[AgentJobResponse])
async def get_agent_jobs(
    agent_name: Optional[str] = Query(None, description="Filter by agent name"),
    status: Optional[JobStatus] = Query(None, description="Filter by status"),
    limit: int = Query(50, ge=1, le=500),
    db: Session = Depends(get_db)
):
    """
    Get recent agent job history.
    """
    query = db.query(AgentJob)
    
    if agent_name:
        query = query.filter(AgentJob.agent_name == agent_name)
    
    if status:
        query = query.filter(AgentJob.status == status)
    
    jobs = query.order_by(desc(AgentJob.created_at)).limit(limit).all()
    
    return jobs


@router.get("/jobs/{job_id}", response_model=AgentJobResponse)
async def get_agent_job(job_id: UUID, db: Session = Depends(get_db)):
    """
    Get specific agent job details.
    """
    job = db.query(AgentJob).filter(AgentJob.id == job_id).first()
    
    if not job:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Job not found"
        )
    
    return job


async def run_agent_job(job_id: UUID, db: Session):
    """
    Background task to execute agent job.
    """
    import logging
    from datetime import datetime
    
    logger = logging.getLogger(__name__)
    
    # Get job
    job = db.query(AgentJob).filter(AgentJob.id == job_id).first()
    if not job:
        return
    
    try:
        # Update job status
        job.status = JobStatus.RUNNING
        job.started_at = datetime.utcnow()
        db.commit()
        
        # Import and run appropriate agent
        if job.agent_name == "beagle":
            from ..agents.beagle.scraper import BeagleScraper
            agent = BeagleScraper(db)
            result = await agent.run_job(job)
            
        elif job.agent_name == "underwriter":
            from ..agents.underwriter.engine import UnderwritingEngine
            agent = UnderwritingEngine(db)
            result = await agent.run_job(job)
            
        elif job.agent_name == "specter":
            from ..agents.specter.vision import SpecterVision
            agent = SpecterVision(db)
            result = await agent.run_job(job)
        
        else:
            raise ValueError(f"Unknown agent: {job.agent_name}")
        
        # Update job with results
        job.status = JobStatus.COMPLETED
        job.completed_at = datetime.utcnow()
        job.result = result
        
        if result.get("records_processed"):
            job.records_processed = result["records_processed"]
        if result.get("records_created"):
            job.records_created = result["records_created"]
        if result.get("records_updated"):
            job.records_updated = result["records_updated"]
        if result.get("errors"):
            job.errors = result["errors"]
        
        db.commit()
        
        logger.info(f"Job {job_id} completed successfully")
        
    except Exception as e:
        logger.error(f"Job {job_id} failed: {e}", exc_info=True)
        
        # Update job with error
        job.status = JobStatus.FAILED
        job.completed_at = datetime.utcnow()
        job.error_log = {"error": str(e), "type": type(e).__name__}
        db.commit()