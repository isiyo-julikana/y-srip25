from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    JWT_SECRET: str = "super_secret_key_change_me_in_env"
    JWT_ALGORITHM: str = "HS256"
    JWT_EXPIRES_MIN: int = 60

    DATABASE_URL: str = "postgresql+asyncpg://isiyo:1wsx2qaz@localhost:5432/labuchet"

    class Config:
        env_file = ".env"

settings = Settings()
