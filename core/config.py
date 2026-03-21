from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """
    Đọc config từ file .env
    Nếu không có file .env → dùng giá trị mặc định
    """
    APP_NAME: str = "Todo App"
    DEBUG: bool = False
    VERSION: str = "3.0.0"
    API_PREFIX: str = "/api/v1"

    class Config:
        env_file = ".env"


# Tạo 1 instance dùng chung toàn app
# File khác muốn dùng thì import cái này
settings = Settings()