from pathlib import Path

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_prefix="FRAME2PROMPT_")

    storage_root: Path = Field(default=Path("data"))
    database_url: str | None = None
    max_upload_bytes: int = Field(default=100 * 1024 * 1024, gt=0)
    max_reference_image_bytes: int = Field(default=20 * 1024 * 1024, gt=0)
    local_only: bool = True
    enable_cloud_vlm: bool = False
    enable_redis: bool = False
    enable_qdrant: bool = False
    enable_langfuse: bool = False
    enable_promptfoo: bool = False
    log_level: str = "INFO"
    cors_origins: str = "http://127.0.0.1:3000,http://localhost:3000"
    ffmpeg_binary: str = "ffmpeg"
    ffprobe_binary: str = "ffprobe"

    @property
    def media_root(self) -> Path:
        return self.storage_root.resolve() / "media"

    @property
    def derived_root(self) -> Path:
        return self.storage_root.resolve() / "derived"

    @property
    def reference_root(self) -> Path:
        return self.storage_root.resolve() / "references"

    @property
    def resolved_database_url(self) -> str:
        if self.database_url:
            return self.database_url
        return f"sqlite:///{self.storage_root.resolve() / 'frame2prompt.db'}"

    @property
    def allowed_origins(self) -> list[str]:
        return [origin.strip() for origin in self.cors_origins.split(",") if origin.strip()]
