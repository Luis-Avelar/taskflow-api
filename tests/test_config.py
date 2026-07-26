from app.core.config import get_settings


def test_settings_load_required_values() -> None:
    settings = get_settings()

    assert settings.app_name == "TaskFlow API"
    assert settings.app_version == "0.1.0"
    assert settings.environment == "development"
    assert settings.database_url.startswith("postgresql+psycopg://")
