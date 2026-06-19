from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    # Docker Compose connection defaults
    redis_backend_database: int = 1
    redis_broker_database: int = 0
    redis_host: str = "valkey"
    redis_password: str = ""
    redis_port: int = 6379

    raster_path: str = "/app/data/dem.tif"


settings = Settings()
