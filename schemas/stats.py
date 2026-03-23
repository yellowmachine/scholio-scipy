from pydantic import BaseModel
from typing import Literal, Optional
from schemas.common import DatasetRef


class DescribeRequest(BaseModel):
    dataset: DatasetRef
    columns: list[str] = []
    percentiles: list[float] = [0.25, 0.5, 0.75]


class TTestRequest(BaseModel):
    dataset: DatasetRef
    test_type: Literal["independent", "paired", "one_sample"]
    column_a: str
    column_b: Optional[str] = None
    popmean: Optional[float] = None
    alternative: Literal["two-sided", "less", "greater"] = "two-sided"
    alpha: float = 0.05
