import os
import json
from typing import List, Optional
from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from dotenv import load_dotenv
from metadata_reader import (
    s3_builder, 
    azure_builder, 
    sharepoint_builder, 
    databricks_builder
)

# Load environment variables from project root
env_path = os.path.join(os.path.dirname(__file__), "..", ".env")
load_dotenv(env_path)

app = FastAPI(title="Metadata Reader API")

# Enable CORS for frontend development
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class MetadataItem(BaseModel):
    path: str
    type: str
    size_bytes: int
    source: str
    last_modified: Optional[str] = None
    owner: Optional[str] = None
    tags: Optional[dict] = None

# Cache to avoid repeated slow cloud scans
metadata_cache = {
    "data": [],
    "last_updated": None
}

def fetch_metadata():
    # Check for local metadata.json first
    json_path = os.path.join(os.path.dirname(__file__), "metadata.json")
    if os.path.exists(json_path):
        try:
            print(f"Loading metadata from {json_path}")
            with open(json_path, "r") as f:
                return json.load(f)
        except Exception as e:
            print(f"Error reading metadata.json: {e}")

    # AWS S3 (Full Discovery)
    try:
        s3 = s3_builder() \
            .access_key_id(os.getenv("AWS_ACCESS_KEY_ID")) \
            .secret_access_key(os.getenv("AWS_SECRET_ACCESS_KEY")) \
            .region(os.getenv("AWS_REGION")) \
            .build()
        s3_files = s3.list_objects()
        all_files.extend([{**item.to_dict(), "source": "aws_s3"} for item in s3_files])
    except Exception as e:
        print(f"S3 Error: {e}")

    # Azure Blob Storage (Full Discovery)
    try:
        azure = azure_builder() \
            .tenant_id(os.getenv("AZURE_TENANT_ID")) \
            .client_id(os.getenv("AZURE_CLIENT_ID")) \
            .client_secret(os.getenv("AZURE_CLIENT_SECRET")) \
            .subscription_id(os.getenv("AZURE_SUBSCRIPTION_ID")) \
            .build()
        azure_files = azure.list_objects()
        print(f"Azure: Found {len(azure_files)} objects")
        all_files.extend([{**item.to_dict(), "source": "azure_blob"} for item in azure_files])
    except Exception as e:
        print(f"Azure Error: {e}")
        import traceback
        traceback.print_exc()

    # SharePoint (Full Discovery)
    try:
        sp = sharepoint_builder() \
            .client_id(os.getenv("SHAREPOINT_CLIENT_ID")) \
            .client_secret(os.getenv("SHAREPOINT_CLIENT_SECRET")) \
            .tenant_id(os.getenv("SHAREPOINT_TENANT_ID")) \
            .build()
        sp_files = sp.list_objects()
        all_files.extend([{**item.to_dict(), "source": "sharepoint"} for item in sp_files])
    except Exception as e:
        print(f"SharePoint Error: {e}")

    # Databricks (Full Discovery)
    try:
        db = databricks_builder() \
            .host(os.getenv("DATABRICKS_HOST")) \
            .token(os.getenv("DATABRICKS_TOKEN")) \
            .build()
        db_files = db.list_objects()
        all_files.extend([{**item.to_dict(), "source": "databricks_volume"} for item in db_files])
    except Exception as e:
        print(f"Databricks Error: {e}")

    return all_files

@app.get("/connectors")
def get_connectors():
    """Returns available connectors and their filter keys."""
    return [
        {"id": "aws_s3", "name": "AWS S3", "filter_key": "bucket"},
        {"id": "azure_blob", "name": "Azure Blob Storage", "filter_key": "container"},
        {"id": "sharepoint", "name": "SharePoint", "filter_key": "site"},
        {"id": "databricks_volume", "name": "Databricks Volume", "filter_key": "volume"}
    ]

@app.get("/metadata", response_model=List[MetadataItem])
def get_metadata(
    connector: Optional[str] = None,
    refresh: bool = False
):
    """
    Fetches metadata with optional filtering by connector.
    """
    global metadata_cache

    if refresh or not metadata_cache["data"]:
        metadata_cache["data"] = fetch_metadata()
    
    data = metadata_cache["data"]

    if connector:
        data = [item for item in data if item.get("source") == connector]

    return data

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
