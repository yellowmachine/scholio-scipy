
 from pydantic_settings import BaseSettings

  class Settings(BaseSettings):
      api_key: str
      minio_endpoint: str
      minio_access_key: str
      minio_secret_key: str
      minio_secure: bool = True

      class Config:
          env_file = ".env"

  settings = Settings()

  6. app/main.py — entry point mínimo

  from fastapi import FastAPI
  from app.routers import stats

  app = FastAPI(title="Scholio SciPy Service", docs_url="/docs")
  app.include_router(stats.router)

  @app.get("/health")
  def health():
      return {"ok": True}
