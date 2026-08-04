from functools import lru_cache
from typing import Literal, Self

from pydantic import Field, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = Field(validation_alias="APP_NAME")
    app_version: str = Field(validation_alias="APP_VERSION")
    environment: Literal["development", "testing", "production"] = Field(
        validation_alias="ENVIRONMENT"
    )
    database_url: str = Field(
        validation_alias="DATABASE_URL",
        min_length=1,
    )
    test_database_url: str = Field(
        validation_alias="TEST_DATABASE_URL",
        min_length=1,
    )

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=True,
        extra="ignore",
    )

    @model_validator(mode="after")
    def validate_database_urls(self) -> Self:
        if self.database_url == self.test_database_url:
            raise ValueError(
                "TEST_DATABASE_URL must be different from DATABASE_URL"
            )

        return self


@lru_cache
def get_settings() -> Settings:
    return Settings()
