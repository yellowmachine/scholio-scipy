
from fastapi import FastAPI
  from app.routers import stats

  app = FastAPI(title="Scholio SciPy Service", docs_url="/docs")
  app.include_router(stats.router)

  @app.get("/health")
  def health():
      return {"ok": True}
