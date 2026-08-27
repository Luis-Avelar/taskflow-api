import uuid
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.api.dependencies import get_db
from app.repositories.project import ProjectRepository
from app.repositories.organization import OrganizationRepository
from app.schemas.project import ProjectCreate, ProjectResponse

router = APIRouter(prefix="/organizations/{organization_id}/projects", tags=["projects"])

@router.post("/", response_model=ProjectResponse, status_code=status.HTTP_201_CREATED)
def create_project(
    organization_id: uuid.UUID,
    project_in: ProjectCreate,
    db: Session = Depends(get_db)
):
    organization = OrganizationRepository.get_by_id(db, organization_id=organization_id)
    if not organization:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Organization not found"
        )
    return ProjectRepository.create(db=db, project_in=project_in, organization_id=organization_id)

@router.get("/", response_model=list[ProjectResponse])
def list_projects(
    organization_id: uuid.UUID,
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db)
):
    organization = OrganizationRepository.get_by_id(db, organization_id=organization_id)
    if not organization:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Organization not found"
        )
    return ProjectRepository.get_by_organization(db=db, organization_id=organization_id, skip=skip, limit=limit)