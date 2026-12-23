from functools import lru_cache
from pathlib import Path

from pydantic import AliasChoices, Field
from pydantic_settings import BaseSettings, SettingsConfigDict

_ENV_FILE = Path(__file__).resolve().parents[2] / ".env"


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=_ENV_FILE, extra="ignore")

    app_env: str = "local"
    snowflake_mode: str = "mock"
    snowflake_account: str = ""
    snowflake_user: str = ""
    snowflake_role: str = ""
    snowflake_warehouse: str = ""
    snowflake_authenticator: str = "externalbrowser"
    snowflake_password: str = ""
    snowflake_database: str = "MANPOWER_REVELIO_PROD"
    snowflake_schema: str = "MANPOWER"
    browser: str = ""
    statement_timeout_s: int = 180
    max_rows: int = 500

    azure_openai_endpoint: str = Field("", validation_alias=AliasChoices("APIM_OPENAI_BASE_URL", "AZURE_OPENAI_ENDPOINT"))
    azure_openai_api_key: str = Field("", validation_alias=AliasChoices("AZURE_OAI_KEY", "AZURE_OPENAI_API_KEY"))
    azure_openai_deployment: str = Field("gpt-4o", validation_alias=AliasChoices("APIM_OPENAI_DEPLOYMENT", "AZURE_OPENAI_DEPLOYMENT"))
    azure_openai_api_version: str = Field(
        "2024-12-01-preview", validation_alias=AliasChoices("APIM_OPENAI_API_VERSION", "AZURE_OPENAI_API_VERSION")
    )
    openai_key_header: str = Field("api-key", validation_alias="APIM_OPENAI_SUBSCRIPTION_HEADER")

    apim_auth_enabled: bool = False
    apim_subscription_key: str = ""
    apim_client_id: str = ""
    apim_client_secret: str = ""
    apim_tenant_id: str = ""
    apim_resource_id: str = ""
    apim_token_url: str = ""
    positions_table: str = "REVELIO_INDIVIDUAL_POSITION_202612"
    postings_table: str = "REVELIO_UNIFIED_POSTINGS_20261216"
    # Empty means scan the fact tables. Set to MB_MARKET_RATES after sql/mb_market_rates.sql has run.
    market_rates_table: str = ""

    @property
    def production(self) -> bool:
        return self.app_env.lower() == "production"

    @property
    def use_mock(self) -> bool:
        return self.snowflake_mode.lower() == "mock"

    @property
    def snowflake_configured(self) -> bool:
        return bool(self.snowflake_account and self.snowflake_user)

    @property
    def llm_configured(self) -> bool:
        return bool(self.azure_openai_endpoint and (self.azure_openai_api_key or self.apim_auth_enabled))


@lru_cache
def get_settings() -> Settings:
    return Settings()
