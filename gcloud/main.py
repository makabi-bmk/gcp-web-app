import json
import uuid
import pandas as pd
from google.cloud import storage, bigquery
import os

storage_client = storage.Client()
bq_client = bigquery.Client()

PROJECT_ID = "gcp-web-app-495307"
DATASET = "web_app_dataset"
TABLE = "web_app_table"
BUCKET_NAME = "web-api-bucket"


def batch(request):
    try:
        # JSON取得
        data = request.get_json()

        if not isinstance(data, list):
            return ("JSONは配列で送ってください", 400)

        # DataFrame化
        df = pd.DataFrame(data)

        # Parquet作成
        local_path = f"/tmp/{uuid.uuid4()}.parquet"
        df.to_parquet(local_path, engine="pyarrow")

        # GCSアップロード
        blob_name = f"data/{uuid.uuid4()}.parquet"
        bucket = storage_client.bucket(BUCKET_NAME)
        blob = bucket.blob(blob_name)
        blob.upload_from_filename(local_path)

        gcs_uri = f"gs://{BUCKET_NAME}/{blob_name}"

        # BigQueryロード
        table_id = f"{PROJECT_ID}.{DATASET}.{TABLE}"

        job_config = bigquery.LoadJobConfig(
            source_format=bigquery.SourceFormat.PARQUET,
            write_disposition="WRITE_APPEND",
        )

        load_job = bq_client.load_table_from_uri(
            gcs_uri,
            table_id,
            job_config=job_config,
        )

        load_job.result()

        return (json.dumps({
            "status": "ok",
            "gcs_uri": gcs_uri
        }), 200, {"Content-Type": "application/json"})

    except Exception as e:
        return (str(e), 500)