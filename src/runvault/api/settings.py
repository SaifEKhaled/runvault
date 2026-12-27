from pydantic import SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    # validation errors would otherwise print the passwords
    model_config = SettingsConfigDict(env_prefix="RUNVAULT_", hide_input_in_errors=True)

    database_url: SecretStr
    s3_endpoint_url: str
    s3_access_key: str
    s3_secret_key: SecretStr
