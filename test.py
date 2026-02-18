import os
import json
from dotenv import load_dotenv
from metadata_reader import (
    s3_builder, 
    azure_builder, 
    sharepoint_builder, 
    databricks_builder
)

# Load local .env file
load_dotenv()

def fetch_all_metadata():
    all_files = []

    # 1. AWS S3 (Full Discovery)
    try:
        s3 = s3_builder() \
            .access_key_id(os.getenv("AWS_ACCESS_KEY_ID")) \
            .secret_access_key(os.getenv("AWS_SECRET_ACCESS_KEY")) \
            .region(os.getenv("AWS_REGION")) \
            .build()
        print(" Scanning AWS S3 (All Buckets)...", end="", flush=True)
        s3_files = s3.list_objects()
        all_files.extend([{**item.to_dict(), "source": "aws_s3"} for item in s3_files])
        print(f" Found {len(s3_files)} items.")
    except Exception as e:
        print(f"\n S3 Error: {e}")

    # 2. Azure Blob Storage (Full Discovery)
    try:
        azure = azure_builder() \
            .tenant_id(os.getenv("AZURE_TENANT_ID")) \
            .client_id(os.getenv("AZURE_CLIENT_ID")) \
            .client_secret(os.getenv("AZURE_CLIENT_SECRET")) \
            .subscription_id(os.getenv("AZURE_SUBSCRIPTION_ID")) \
            .build()
        print(" Scanning Azure (All Storage Accounts & Containers)...", end="", flush=True)
        azure_files = azure.list_objects()
        all_files.extend([{**item.to_dict(), "source": "azure_blob"} for item in azure_files])
        print(f" Found {len(azure_files)} items.")
    except Exception as e:
        print(f"\n Azure Error: {e}")

    # 3. SharePoint (Full Discovery)
    try:
        sp = sharepoint_builder() \
            .client_id(os.getenv("SHAREPOINT_CLIENT_ID")) \
            .client_secret(os.getenv("SHAREPOINT_CLIENT_SECRET")) \
            .tenant_id(os.getenv("SHAREPOINT_TENANT_ID")) \
            .build()
        print(" Scanning SharePoint (All Sites & Libraries)...", end="", flush=True)
        sp_files = sp.list_objects()
        all_files.extend([{**item.to_dict(), "source": "sharepoint"} for item in sp_files])
        print(f" Found {len(sp_files)} items.")
    except Exception as e:
        print(f"\n SharePoint Error: {e}")

    # 4. Databricks (Full Discovery)
    try:
        db = databricks_builder() \
            .host(os.getenv("DATABRICKS_HOST")) \
            .token(os.getenv("DATABRICKS_TOKEN")) \
            .build()
        print(" Scanning Databricks (All Catalogs, Schemas & Volumes)...", end="", flush=True)
        db_files = db.list_objects()
        all_files.extend([{**item.to_dict(), "source": "databricks_volume"} for item in db_files])
        print(f" Found {len(db_files)} items.")
    except Exception as e:
        print(f"\n Databricks Error: {e}")

    return all_files

if __name__ == "__main__":
    try:
        metadata_list = fetch_all_metadata()
        
        # Save to backend/metadata.json
        output_path = os.path.join(os.path.dirname(__file__), "backend", "metadata.json")
        with open(output_path, "w") as f:
            # We already converted to dict in fetch_all_metadata loop above, wait no, 
            # fetch_all_metadata returns list of dicts now because of my change above?
            # actually checking the list comprehension above:
            # all_files.extend([{**item.to_dict(), "source": "aws_s3"} for item in s3_files])
            # yes, it returns dicts now.
            json.dump(metadata_list, f, indent=2)
            
        print(f"\n Metadata saved to {output_path}")
        print(f"Total items: {len(metadata_list)}")
        
    except Exception as e:
        print(f"Critical Error: {e}")


