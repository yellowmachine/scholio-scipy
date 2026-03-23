from pydantic import BaseModel
from typing import Optional


class DatasetRef(BaseModel):
    bucket: str
    object_key: str
    format: Optional[str] = "csv"
    options: Optional[dict] = {}
