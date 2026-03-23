import time
import numpy as np
from scipy import stats as scipy_stats
from fastapi import APIRouter, Depends, HTTPException
from app.dependencies import get_minio, verify_api_key
from app.loader import load_dataframe
from schemas.stats import DescribeRequest, TTestRequest

router = APIRouter(prefix="/stats", dependencies=[Depends(verify_api_key)])


@router.post("/describe")
async def describe(req: DescribeRequest, minio=Depends(get_minio)):
    t0 = time.monotonic_ns()
    df = load_dataframe(minio, req.dataset)
    cols = req.columns or df.select_dtypes("number").columns.tolist()
    result = df[cols].describe(percentiles=req.percentiles).to_dict()
    return {
        "ok": True,
        "processing_ms": (time.monotonic_ns() - t0) // 1_000_000,
        "data": result,
        "metadata": {"rows": len(df), "columns_analyzed": len(cols)}
    }


@router.post("/ttest")
async def ttest(req: TTestRequest, minio=Depends(get_minio)):
    t0 = time.monotonic_ns()
    df = load_dataframe(minio, req.dataset)

    a = df[req.column_a].dropna().values

    match req.test_type:
        case "independent":
            b = df[req.column_b].dropna().values
            result = scipy_stats.ttest_ind(a, b, alternative=req.alternative)
            ci = result.confidence_interval(confidence_level=1 - req.alpha)
            pooled_std = np.sqrt((a.std() ** 2 + b.std() ** 2) / 2)
            cohens_d = round(float(abs(a.mean() - b.mean()) / pooled_std), 3) if pooled_std else None
        case "paired":
            b = df[req.column_b].dropna().values
            result = scipy_stats.ttest_rel(a, b, alternative=req.alternative)
            ci = result.confidence_interval(confidence_level=1 - req.alpha)
            cohens_d = None
        case "one_sample":
            result = scipy_stats.ttest_1samp(a, req.popmean, alternative=req.alternative)
            ci = result.confidence_interval(confidence_level=1 - req.alpha)
            cohens_d = None
        case _:
            raise HTTPException(400, "Unknown test_type")

    reject = bool(result.pvalue < req.alpha)
    p = round(float(result.pvalue), 6)
    interpretation = (
        f"{'Significant' if reject else 'No significant'} difference at α={req.alpha} (p={p})."
        + (f" Medium effect (d={cohens_d})." if cohens_d else "")
    )

    return {
        "ok": True,
        "processing_ms": (time.monotonic_ns() - t0) // 1_000_000,
        "data": {
            "statistic": round(float(result.statistic), 4),
            "p_value": p,
            "reject_null": reject,
            "degrees_of_freedom": round(float(result.df), 1),
            "confidence_interval": [round(float(ci.low), 4), round(float(ci.high), 4)],
            "cohens_d": cohens_d,
            "interpretation": interpretation
        }
    }
