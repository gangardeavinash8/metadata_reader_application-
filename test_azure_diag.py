import os
from azure.identity import ClientSecretCredential
from azure.mgmt.storage import StorageManagementClient
from azure.storage.blob import BlobServiceClient
from dotenv import load_dotenv

load_dotenv()

def test_azure():
    sub_id = os.getenv("AZURE_SUBSCRIPTION_ID")
    tenant_id = os.getenv("AZURE_TENANT_ID")
    client_id = os.getenv("AZURE_CLIENT_ID")
    client_secret = os.getenv("AZURE_CLIENT_SECRET")
    
    print(f"Testing with Subscription: {sub_id}")
    
    credential = ClientSecretCredential(
        tenant_id=tenant_id,
        client_id=client_id,
        client_secret=client_secret
    )
    
    # 1. Management Plane - List Accounts
    mgmt_client = StorageManagementClient(credential, sub_id)
    print("Listing Storage Accounts...")
    accounts = list(mgmt_client.storage_accounts.list())
    print(f"Found {len(accounts)} accounts.")
    
    for acct in accounts:
        print(f"\nChecking Account: {acct.name}")
        account_url = f"https://{acct.name}.blob.core.windows.net"
        
        try:
            # 2. Data Plane - List Containers
            blob_service_client = BlobServiceClient(account_url, credential=credential)
            containers = list(blob_service_client.list_containers())
            print(f"  Found {len(containers)} containers: {[c.name for c in containers]}")
            
            for container in containers:
                try:
                    container_client = blob_service_client.get_container_client(container.name)
                    blobs = list(container_client.list_blobs(results_per_page=5))
                    print(f"    Container {container.name}: Found {len(blobs)} blobs (first 5: {[b.name for b in blobs]})")
                except Exception as e:
                    print(f"    ❌ Error listing blobs in {container.name}: {e}")
        except Exception as e:
            print(f"  ❌ Error listing containers in {acct.name}: {e}")

if __name__ == "__main__":
    test_azure()
