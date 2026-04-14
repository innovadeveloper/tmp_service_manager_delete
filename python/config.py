from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_prefix="JANUS_", env_file=".env", extra="ignore")

    # Janus
    janus_http: str = "https://streaming-service.abexa.pe/janus"

    # Puerto RTP
    range_start: int = 20000
    range_end: int = 20100

    # Redis
    redis_host: str = "127.0.0.1"
    redis_port: int = 6379
    redis_channel: str = "ports"

    # Estado local
    state_dir: str = "/tmp/janus-pool"

    @property
    def db_path(self) -> str:
        return f"{self.state_dir}/janus.db"


settings = Settings()
