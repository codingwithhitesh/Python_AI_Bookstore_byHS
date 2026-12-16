from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    database_url: str = "sqlite:///./bookstore.db"
    groq_api_key: str = ""
    groq_model: str = "llama-3.3-70b-versatile"
    ollama_base_url: str = "http://localhost:11434"
    ollama_embedding_model: str = "nomic-embed-text"
    chroma_dir: str = "./chroma_db"
    pdf_directory: str = "./docs"

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")


settings = Settings()
