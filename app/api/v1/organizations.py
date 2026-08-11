from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query, Response, status
from sqlalchemy.orm import Session

from app.api.dependencies import get_db
from app.schemas.organization import (
    OrganizationCreate,
    OrganizationListResponse,
    OrganizationRead,
    OrganizationUpdate,
)
from app.services.organization import (
    OrganizationNotFoundError,
    OrganizationService,
    OrganizationSlugConflictError,
)


router = APIRouter(prefix="/organizations")


@router.post(
    "",
    response_model=OrganizationRead,
    status_code=status.HTTP_201_CREATED,
    responses={
        status.HTTP_409_CONFLICT: {
            "description": "An organization with this slug already exists."
        }
    },
)
def create_organization(
    payload: OrganizationCreate,
    db: Annotated[Session, Depends(get_db)],
) -> OrganizationRead:
    service = OrganizationService(db)

    try:
        organization = service.create(
            name=payload.name,
            slug=payload.slug,
        )
    except OrganizationSlugConflictError as exc:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="An organization with this slug already exists.",
        ) from exc

    return OrganizationRead.model_validate(organization)


@router.get(
    "",
    response_model=OrganizationListResponse,
)
def list_organizations(
    db: Annotated[Session, Depends(get_db)],
    offset: Annotated[int, Query(ge=0)] = 0,
    limit: Annotated[int, Query(ge=1, le=100)] = 20,
) -> OrganizationListResponse:
    service = OrganizationService(db)
    organizations, total = service.list(
        offset=offset,
        limit=limit,
    )

    return OrganizationListResponse(
        items=organizations,
        total=total,
        offset=offset,
        limit=limit,
    )


@router.get(
    "/{organization_id}",
    response_model=OrganizationRead,
    responses={
        status.HTTP_404_NOT_FOUND: {
            "description": "Organization not found."
        }
    },
)
def get_organization(
    organization_id: UUID,
    db: Annotated[Session, Depends(get_db)],
) -> OrganizationRead:
    service = OrganizationService(db)

    try:
        organization = service.get_by_id(organization_id)
    except OrganizationNotFoundError as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Organization not found.",
        ) from exc

    return OrganizationRead.model_validate(organization)


@router.patch(
    "/{organization_id}",
    response_model=OrganizationRead,
    responses={
        status.HTTP_404_NOT_FOUND: {
            "description": "Organization not found."
        },
        status.HTTP_409_CONFLICT: {
            "description": "An organization with this slug already exists."
        },
    },
)
def update_organization(
    organization_id: UUID,
    payload: OrganizationUpdate,
    db: Annotated[Session, Depends(get_db)],
) -> OrganizationRead:
    service = OrganizationService(db)

    try:
        organization = service.update(
            organization_id,
            changes=payload.model_dump(exclude_unset=True),
        )
    except OrganizationNotFoundError as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Organization not found.",
        ) from exc
    except OrganizationSlugConflictError as exc:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="An organization with this slug already exists.",
        ) from exc

    return OrganizationRead.model_validate(organization)


@router.delete(
    "/{organization_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    response_class=Response,
    responses={
        status.HTTP_404_NOT_FOUND: {
            "description": "Organization not found."
        }
    },
)
def delete_organization(
    organization_id: UUID,
    db: Annotated[Session, Depends(get_db)],
) -> Response:
    service = OrganizationService(db)

    try:
        service.delete(organization_id)
    except OrganizationNotFoundError as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Organization not found.",
        ) from exc

    return Response(status_code=status.HTTP_204_NO_CONTENT)
