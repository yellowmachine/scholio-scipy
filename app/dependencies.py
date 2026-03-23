from fastapi import Security, HTTPException
from fastapi.security import APIKeyHeader
from minio import Minio
from app.config import settings

api_key_header = APIKeyHeader(name="X-API-Key")

def verify_api_key(key: str = Security(api_key_header)):
    if key != settings.api_key:
        raise HTTPException(403, "Invalid API key")

_minio: Minio | None = None

def get_minio() -> Minio:
    global _minio
    if _minio is None:
        _minio = Minio(
            settings.minio_endpoint,
            access_key=settings.minio_access_key,
            secret_key=settings.minio_secret_key,
            secure=settings.minio_secure,
        )
    return _minio
