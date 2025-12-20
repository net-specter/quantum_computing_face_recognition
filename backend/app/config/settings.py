# from pydantic_settings import BaseSettings, SettingsConfigDict
# from pydantic import Field


# class Settings(BaseSettings):
#     APP_NAME: str = "Pose Avatar Backend"
#     DEBUG: bool = True

#     # Telegram Bot
#     telegram_bot_token: str = Field(..., alias="TELEGRAM_BOT_TOKEN")
#     telegram_bot_username: str = Field(..., alias="TELEGRAM_BOT_USERNAME")

#     # Supabase
#     supabase_url: str = Field(..., alias="SUPABASE_URL")
#     supabase_key: str = Field(..., alias="SUPABASE_KEY")
#     supabase_bucket_uploads: str = Field(..., alias="SUPABASE_BUCKET_UPLOADS")
#     supabase_bucket_generated_images: str = Field(..., alias="SUPABASE_BUCKET_GENERATED_IMAGES")

#     # Google API
#     google_api_key: str = Field(..., alias="GOOGLE_API_KEY")
#     generative_model: str = Field(..., alias="GenerativeModel")

#     # Config
#     model_config = SettingsConfigDict(env_file=".env", extra="ignore", populate_by_name=True)


# settings = Settings()
from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    APP_NAME: str = "Pose Avatar Backend"
    DEBUG: bool = True

    # Config
    model_config = SettingsConfigDict(env_file=".env", extra="ignore", populate_by_name=True)

settings = Settings()