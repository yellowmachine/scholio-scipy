import io
import pandas as pd
from minio import Minio
from minio.error import S3Error
from fastapi import HTTPException
from schemas.common import DatasetRef


def load_dataframe(client: Minio, ref: DatasetRef) -> pd.DataFrame:
    try:
        response = client.get_object(ref.bucket, ref.object_key)
        data = response.read()
    except S3Error as e:
        if e.code == "NoSuchKey":
            raise HTTPException(404, {"error": "dataset_not_found", "message": str(e)})
        raise HTTPException(502, {"error": "minio_error", "message": str(e)})
    finally:
        response.close()
        response.release_conn()

    opts = ref.options or {}
    match ref.format:
        case "csv":     return pd.read_csv(io.BytesIO(data), **opts)
        case "tsv":     return pd.read_csv(io.BytesIO(data), sep="\t", **opts)
        case "parquet": return pd.read_parquet(io.BytesIO(data))
        case "json":    return pd.read_json(io.BytesIO(data), **opts)
        case _:         return pd.read_csv(io.BytesIO(data))
