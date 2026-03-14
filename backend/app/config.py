from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    mongodb_url: str = "mongodb://localhost:27017"
    database_name: str = "meeting_agent"
    jwt_secret: str = "dev-secret-change-in-production"
    jwt_algorithm: str = "HS256"
    jwt_expire_minutes: int = 1440  # 24 hours
    ai_service: str = "mock"  # "mock" | "openai"
    openai_api_key: str = ""
    grow_service: str = "mock"  # "mock" | "live"
    grow_user_id: str = ""
    grow_page_code: str = ""
    grow_api_key: str = ""
    grow_base_url: str = "https://sandbox.meshulam.co.il/api/light/server/1.0"
    storage_path: str = "./storage"

    model_config = {"env_file": ".env", "env_file_encoding": "utf-8"}


settings = Settings()
