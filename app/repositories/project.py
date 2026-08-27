import uuid
from sqlalchemy.orm import Session
from app.models.project import Project
from app.schemas.project import ProjectCreate

class ProjectRepository:
    @staticmethod
    def create(db: Session, project_in: ProjectCreate, organization_id: uuid.UUID) -> Project:
        db_project = Project(
            name=project_in.name,
            description=project_in.description,
            status=project_in.status,
            organization_id=organization_id
        )
        db.add(db_project)
        db.commit()
        db.refresh(db_project)
        return db_project

    @staticmethod
    def get_by_organization(db: Session, organization_id: uuid.UUID, skip: int = 0, limit: int = 100) -> list[Project]:
        return db.query(Project).filter(Project.organization_id == organization_id).offset(skip).limit(limit).all()
