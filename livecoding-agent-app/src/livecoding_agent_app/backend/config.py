from importlib import resources
from pydantic_settings import BaseSettings, SettingsConfigDict
from pathlib import Path
from pydantic import Field
from dotenv import load_dotenv
from typing import ClassVar

# App configuration constants - CHANGE THESE FOR YOUR PROJECT
APP_NAME = "livecoding-agent-app"
APP_SLUG = "livecoding_agent_app"
API_PREFIX = "/api"

# project root is the parent of the src folder
project_root = Path(__file__).parent.parent.parent.parent
env_file = project_root / ".env"

if env_file.exists():
    load_dotenv(dotenv_path=env_file)


class AppConfig(BaseSettings):
    model_config: ClassVar[SettingsConfigDict] = SettingsConfigDict(
        env_file=env_file, env_prefix=f"{APP_SLUG.upper()}_", extra="ignore"
    )
    app_name: str = Field(default=APP_NAME)
    api_prefix: str = Field(default=API_PREFIX)

    @property
    def static_assets_path(self) -> Path:
        return Path(str(resources.files(APP_SLUG))).joinpath("__dist__")


conf = AppConfig()
