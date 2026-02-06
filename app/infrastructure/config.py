from pydantic import HttpUrl, Field
from pydantic_settings import BaseSettings, SettingsConfigDict
from functools import lru_cache

class Settings(BaseSettings):
    APP_NAME: str = Field(default="APS Auth Service")
    APP_VERSION: str = Field(default="1.0.0")
    ENVIRONMENT: str = Field(default="development")
    PORT: int = Field(default=8000)
    
    APS_CLIENT_ID: str
    APS_CLIENT_SECRET: str
    APS_SCOPES: str = Field(default="data:read")
    APS_AUTH_URL: HttpUrl

    ACC_ACCOUNT_ID: str
    APS_DATA_CONNECTOR_URL: HttpUrl

    GCP_BUCKET_NAME: str
    GCP_STORAGE_PATH_PREFIX: str = "acc-exports"

    BQ_DATASET_NAME: str = "acc_raw_data"

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

@lru_cache()
def get_settings():
    return Settings()