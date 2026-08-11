from uuid import UUID

from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.models.organization import Organization
from app.repositories.organization import OrganizationRepository


class OrganizationSlugConflictError(Exception):
    pass


class OrganizationNotFoundError(Exception):
    pass


class OrganizationService:
    def __init__(self, db: Session) -> None:
        self.db = db
        self.repository = OrganizationRepository(db)

    @staticmethod
    def _is_slug_conflict(exc: IntegrityError) -> bool:
        diagnostic = getattr(exc.orig, "diag", None)
        constraint_name = getattr(
            diagnostic,
            "constraint_name",
            None,
        )

        return constraint_name == "uq_organizations_slug"

    def create(self, *, name: str, slug: str) -> Organization:
        existing_organization = self.repository.get_by_slug(slug)

        if existing_organization is not None:
            raise OrganizationSlugConflictError

        try:
            organization = self.repository.create(
                name=name,
                slug=slug,
            )
            self.db.commit()
            self.db.refresh(organization)
        except IntegrityError as exc:
            self.db.rollback()

            if self._is_slug_conflict(exc):
                raise OrganizationSlugConflictError from exc

            raise

        return organization

    def update(
        self,
        organization_id: UUID,
        *,
        changes: dict[str, str],
    ) -> Organization:
        organization = self.get_by_id(organization_id)

        new_slug = changes.get("slug")

        if new_slug is not None and new_slug != organization.slug:
            existing_organization = self.repository.get_by_slug(
                new_slug
            )

            if existing_organization is not None:
                raise OrganizationSlugConflictError

        try:
            organization = self.repository.update(
                organization,
                changes=changes,
            )
            self.db.commit()
            self.db.refresh(organization)
        except IntegrityError as exc:
            self.db.rollback()

            if self._is_slug_conflict(exc):
                raise OrganizationSlugConflictError from exc

            raise

        return organization

    def delete(self, organization_id: UUID) -> None:
        organization = self.get_by_id(organization_id)

        try:
            self.repository.delete(organization)
            self.db.commit()
        except IntegrityError:
            self.db.rollback()
            raise

    def get_by_id(self, organization_id: UUID) -> Organization:
        organization = self.repository.get_by_id(organization_id)

        if organization is None:
            raise OrganizationNotFoundError

        return organization

    def list(
        self,
        *,
        offset: int,
        limit: int,
    ) -> tuple[list[Organization], int]:
        organizations = self.repository.list(
            offset=offset,
            limit=limit,
        )
        total = self.repository.count()

        return organizations, total
