from datetime import datetime
from uuid import UUID

from fastapi.testclient import TestClient


def test_create_organization_returns_201(
    client: TestClient,
) -> None:
    response = client.post(
        "/api/v1/organizations",
        json={
            "name": "  Nexora  ",
            "slug": "nexora",
        },
    )

    assert response.status_code == 201

    response_data = response.json()

    assert set(response_data) == {
        "id",
        "name",
        "slug",
        "created_at",
        "updated_at",
    }
    assert UUID(response_data["id"])
    assert response_data["name"] == "Nexora"
    assert response_data["slug"] == "nexora"

    created_at = datetime.fromisoformat(response_data["created_at"])
    updated_at = datetime.fromisoformat(response_data["updated_at"])

    assert created_at.tzinfo is not None
    assert updated_at.tzinfo is not None


def test_create_duplicate_slug_returns_409(
    client: TestClient,
) -> None:
    payload = {
        "name": "Nexora",
        "slug": "nexora",
    }

    first_response = client.post(
        "/api/v1/organizations",
        json=payload,
    )
    duplicate_response = client.post(
        "/api/v1/organizations",
        json=payload,
    )

    assert first_response.status_code == 201
    assert duplicate_response.status_code == 409
    assert duplicate_response.json() == {
        "detail": "An organization with this slug already exists."
    }


def test_create_organization_with_invalid_slug_returns_422(
    client: TestClient,
) -> None:
    response = client.post(
        "/api/v1/organizations",
        json={
            "name": "Nexora",
            "slug": "Nexora Digital",
        },
    )

    assert response.status_code == 422


def test_create_organization_without_name_returns_422(
    client: TestClient,
) -> None:
    response = client.post(
        "/api/v1/organizations",
        json={
            "slug": "nexora",
        },
    )

    assert response.status_code == 422


def test_create_organization_with_unexpected_field_returns_422(
    client: TestClient,
) -> None:
    response = client.post(
        "/api/v1/organizations",
        json={
            "name": "Nexora",
            "slug": "nexora",
            "id": "unexpected",
        },
    )

    assert response.status_code == 422


def test_list_organizations_returns_items_and_metadata(
    client: TestClient,
) -> None:
    client.post(
        "/api/v1/organizations",
        json={"name": "Nexora", "slug": "nexora"},
    )
    client.post(
        "/api/v1/organizations",
        json={"name": "TaskFlow", "slug": "taskflow"},
    )

    response = client.get("/api/v1/organizations")

    assert response.status_code == 200

    response_data = response.json()

    assert response_data["total"] == 2
    assert response_data["offset"] == 0
    assert response_data["limit"] == 20
    assert len(response_data["items"]) == 2
    assert {
        item["slug"]
        for item in response_data["items"]
    } == {"nexora", "taskflow"}


def test_list_organizations_respects_pagination(
    client: TestClient,
) -> None:
    for number in range(1, 4):
        client.post(
            "/api/v1/organizations",
            json={
                "name": f"Organization {number}",
                "slug": f"organization-{number}",
            },
        )

    complete_response = client.get(
        "/api/v1/organizations?offset=0&limit=100"
    )
    paginated_response = client.get(
        "/api/v1/organizations?offset=1&limit=1"
    )

    assert complete_response.status_code == 200
    assert paginated_response.status_code == 200

    complete_data = complete_response.json()
    paginated_data = paginated_response.json()

    assert paginated_data["total"] == 3
    assert paginated_data["offset"] == 1
    assert paginated_data["limit"] == 1
    assert len(paginated_data["items"]) == 1
    assert (
        paginated_data["items"][0]["id"]
        == complete_data["items"][1]["id"]
    )


def test_get_existing_organization_returns_200(
    client: TestClient,
) -> None:
    create_response = client.post(
        "/api/v1/organizations",
        json={
            "name": "Nexora",
            "slug": "nexora",
        },
    )
    organization_id = create_response.json()["id"]

    response = client.get(
        f"/api/v1/organizations/{organization_id}"
    )

    assert response.status_code == 200
    assert response.json()["id"] == organization_id
    assert response.json()["slug"] == "nexora"


def test_get_unknown_organization_returns_404(
    client: TestClient,
) -> None:
    unknown_id = "00000000-0000-0000-0000-000000000001"

    response = client.get(
        f"/api/v1/organizations/{unknown_id}"
    )

    assert response.status_code == 404
    assert response.json() == {
        "detail": "Organization not found."
    }


def test_get_organization_with_invalid_uuid_returns_422(
    client: TestClient,
) -> None:
    response = client.get(
        "/api/v1/organizations/not-a-valid-uuid"
    )

    assert response.status_code == 422


def test_list_organizations_with_negative_offset_returns_422(
    client: TestClient,
) -> None:
    response = client.get(
        "/api/v1/organizations?offset=-1&limit=20"
    )

    assert response.status_code == 422


def test_list_organizations_with_excessive_limit_returns_422(
    client: TestClient,
) -> None:
    response = client.get(
        "/api/v1/organizations?offset=0&limit=101"
    )

    assert response.status_code == 422


def test_patch_organization_name_preserves_other_fields(
    client: TestClient,
) -> None:
    create_response = client.post(
        "/api/v1/organizations",
        json={
            "name": "Nexora",
            "slug": "nexora",
        },
    )
    original = create_response.json()

    response = client.patch(
        f"/api/v1/organizations/{original['id']}",
        json={
            "name": "  Nexora Digital  ",
        },
    )

    assert response.status_code == 200

    updated = response.json()

    assert updated["name"] == "Nexora Digital"
    assert updated["slug"] == original["slug"]
    assert updated["id"] == original["id"]
    assert updated["created_at"] == original["created_at"]


def test_patch_organization_slug_preserves_name(
    client: TestClient,
) -> None:
    create_response = client.post(
        "/api/v1/organizations",
        json={
            "name": "Nexora",
            "slug": "nexora",
        },
    )
    original = create_response.json()

    response = client.patch(
        f"/api/v1/organizations/{original['id']}",
        json={
            "slug": "nexora-digital",
        },
    )

    assert response.status_code == 200

    updated = response.json()

    assert updated["slug"] == "nexora-digital"
    assert updated["name"] == original["name"]
    assert updated["id"] == original["id"]
    assert updated["created_at"] == original["created_at"]


def test_patch_organization_name_and_slug_returns_updated_fields(
    client: TestClient,
) -> None:
    create_response = client.post(
        "/api/v1/organizations",
        json={
            "name": "Nexora",
            "slug": "nexora",
        },
    )
    original = create_response.json()

    response = client.patch(
        f"/api/v1/organizations/{original['id']}",
        json={
            "name": "Nexora Digital",
            "slug": "nexora-digital",
        },
    )

    assert response.status_code == 200

    updated = response.json()

    assert updated["name"] == "Nexora Digital"
    assert updated["slug"] == "nexora-digital"
    assert updated["id"] == original["id"]
    assert updated["created_at"] == original["created_at"]


def test_patch_organization_with_empty_body_returns_422(
    client: TestClient,
) -> None:
    response = client.patch(
        "/api/v1/organizations/00000000-0000-0000-0000-000000000001",
        json={},
    )

    assert response.status_code == 422


def test_patch_organization_with_blank_name_returns_422(
    client: TestClient,
) -> None:
    response = client.patch(
        "/api/v1/organizations/00000000-0000-0000-0000-000000000001",
        json={"name": "   "},
    )

    assert response.status_code == 422


def test_patch_organization_with_invalid_slug_returns_422(
    client: TestClient,
) -> None:
    response = client.patch(
        "/api/v1/organizations/00000000-0000-0000-0000-000000000001",
        json={"slug": "Nexora Digital"},
    )

    assert response.status_code == 422


def test_patch_organization_with_unexpected_field_returns_422(
    client: TestClient,
) -> None:
    response = client.patch(
        "/api/v1/organizations/00000000-0000-0000-0000-000000000001",
        json={"id": "unexpected"},
    )

    assert response.status_code == 422


def test_patch_organization_with_null_field_returns_422(
    client: TestClient,
) -> None:
    response = client.patch(
        "/api/v1/organizations/00000000-0000-0000-0000-000000000001",
        json={"name": None},
    )

    assert response.status_code == 422


def test_patch_organization_with_both_fields_null_returns_422(
    client: TestClient,
) -> None:
    response = client.patch(
        "/api/v1/organizations/00000000-0000-0000-0000-000000000001",
        json={
            "name": None,
            "slug": None,
        },
    )

    assert response.status_code == 422


def test_patch_organization_with_invalid_uuid_returns_422(
    client: TestClient,
) -> None:
    response = client.patch(
        "/api/v1/organizations/not-a-valid-uuid",
        json={"name": "Nexora Digital"},
    )

    assert response.status_code == 422


def test_patch_unknown_organization_returns_404(
    client: TestClient,
) -> None:
    response = client.patch(
        "/api/v1/organizations/00000000-0000-0000-0000-000000000001",
        json={"name": "Nexora Digital"},
    )

    assert response.status_code == 404
    assert response.json() == {
        "detail": "Organization not found."
    }


def test_patch_organization_allows_same_slug(
    client: TestClient,
) -> None:
    create_response = client.post(
        "/api/v1/organizations",
        json={
            "name": "Nexora",
            "slug": "nexora",
        },
    )
    organization = create_response.json()

    response = client.patch(
        f"/api/v1/organizations/{organization['id']}",
        json={
            "slug": "nexora",
        },
    )

    assert response.status_code == 200
    assert response.json()["slug"] == "nexora"


def test_patch_organization_to_existing_slug_returns_409(
    client: TestClient,
) -> None:
    first_response = client.post(
        "/api/v1/organizations",
        json={
            "name": "Nexora",
            "slug": "nexora",
        },
    )
    second_response = client.post(
        "/api/v1/organizations",
        json={
            "name": "TaskFlow",
            "slug": "taskflow",
        },
    )

    first = first_response.json()
    second = second_response.json()

    conflict_response = client.patch(
        f"/api/v1/organizations/{first['id']}",
        json={
            "slug": second["slug"],
        },
    )

    assert conflict_response.status_code == 409
    assert conflict_response.json() == {
        "detail": "An organization with this slug already exists."
    }

    original_response = client.get(
        f"/api/v1/organizations/{first['id']}"
    )

    assert original_response.status_code == 200
    assert original_response.json()["slug"] == "nexora"


def test_delete_existing_organization_returns_204_without_body(
    client: TestClient,
) -> None:
    create_response = client.post(
        "/api/v1/organizations",
        json={
            "name": "Nexora",
            "slug": "nexora",
        },
    )
    organization_id = create_response.json()["id"]

    response = client.delete(
        f"/api/v1/organizations/{organization_id}"
    )

    assert response.status_code == 204
    assert response.content == b""


def test_delete_removes_organization_and_decreases_total(
    client: TestClient,
) -> None:
    first_response = client.post(
        "/api/v1/organizations",
        json={
            "name": "Nexora",
            "slug": "nexora",
        },
    )
    client.post(
        "/api/v1/organizations",
        json={
            "name": "TaskFlow",
            "slug": "taskflow",
        },
    )

    organization_id = first_response.json()["id"]

    before_delete = client.get("/api/v1/organizations")
    delete_response = client.delete(
        f"/api/v1/organizations/{organization_id}"
    )
    after_delete = client.get("/api/v1/organizations")
    deleted_organization = client.get(
        f"/api/v1/organizations/{organization_id}"
    )

    assert before_delete.json()["total"] == 2
    assert delete_response.status_code == 204
    assert after_delete.json()["total"] == 1
    assert deleted_organization.status_code == 404


def test_delete_unknown_organization_returns_404(
    client: TestClient,
) -> None:
    response = client.delete(
        "/api/v1/organizations/00000000-0000-0000-0000-000000000001"
    )

    assert response.status_code == 404
    assert response.json() == {
        "detail": "Organization not found."
    }


def test_delete_organization_with_invalid_uuid_returns_422(
    client: TestClient,
) -> None:
    response = client.delete(
        "/api/v1/organizations/not-a-valid-uuid"
    )

    assert response.status_code == 422


def test_delete_organization_twice_returns_404_on_second_request(
    client: TestClient,
) -> None:
    create_response = client.post(
        "/api/v1/organizations",
        json={
            "name": "Nexora",
            "slug": "nexora",
        },
    )
    organization_id = create_response.json()["id"]

    first_delete = client.delete(
        f"/api/v1/organizations/{organization_id}"
    )
    second_delete = client.delete(
        f"/api/v1/organizations/{organization_id}"
    )

    assert first_delete.status_code == 204
    assert second_delete.status_code == 404
    assert second_delete.json() == {
        "detail": "Organization not found."
    }
