from uuid import UUID

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.models.organization import Organization


class OrganizationRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def create(self, *, name: str, slug: str) -> Organization:
        organization = Organization(
            name=name,
            slug=slug,
        )

        self.db.add(organization)
        self.db.flush()

        return organization

    def get_by_id(self, organization_id: UUID) -> Organization | None:
        statement = select(Organization).where(
            Organization.id == organization_id
        )

        return self.db.scalar(statement)

    def get_by_slug(self, slug: str) -> Organization | None:
        statement = select(Organization).where(
            Organization.slug == slug
        )

        return self.db.scalar(statement)

    def list(self, *, offset: int, limit: int) -> list[Organization]:
        statement = (
            select(Organization)
            .order_by(
                Organization.created_at.asc(),
                Organization.id.asc(),
            )
            .offset(offset)
            .limit(limit)
        )

        return list(self.db.scalars(statement).all())

    def update(
        self,
        organization: Organization,
        *,
        changes: dict[str, str],
    ) -> Organization:
        for field, value in changes.items():
            setattr(organization, field, value)

        self.db.flush()

        return organization

    def delete(self, organization: Organization) -> None:
        self.db.delete(organization)
        self.db.flush()

    def count(self) -> int:
        statement = select(func.count()).select_from(Organization)

        return self.db.scalar(statement) or 0
