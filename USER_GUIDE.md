# Cloud Explorer - User Guide

Cloud Explorer is a unified metadata viewer for your multi-cloud storage systems. It allows you to view and search metadata from AWS S3, Azure Blob Storage, SharePoint, and Databricks in a single interface.

## Prerequisites

Before you begin, ensure you have the following installed on your system:
- **Python 3.8+**
- **Node.js 14+** and **npm**

## Installation

### 1. Clone the Repository
Clone this repository to your local machine.

### 2. Backend Setup
Navigate to the `backend` directory and install the required Python packages.

First, install the backend dependencies:
```bash
cd backend
pip install -r requirements.txt
```

Then, install the custom `metadata_reader` package using the provided wheel file (ensure you pick the latest version):
```bash
pip install metadata_reader-0.3.18-py3-none-any.whl
```
*Note: If newer versions are available, update the filename accordingly.*

### 3. Frontend Setup
Navigate to the `frontend` directory and install the JavaScript dependencies.

```bash
cd frontend
npm install
```

## Configuration

Create a `.env` file in the root directory of the project to store your cloud provider credentials. You can use the example below as a template:

```env
# AWS S3
AWS_ACCESS_KEY_ID=your_access_key
AWS_SECRET_ACCESS_KEY=your_secret_key
AWS_REGION=us-east-1

# Azure Blob Storage
AZURE_TENANT_ID=your_tenant_id
AZURE_CLIENT_ID=your_client_id
AZURE_CLIENT_SECRET=your_client_secret
AZURE_SUBSCRIPTION_ID=your_subscription_id

# SharePoint
SHAREPOINT_CLIENT_ID=your_client_id
SHAREPOINT_CLIENT_SECRET=your_client_secret
SHAREPOINT_TENANT_ID=your_tenant_id

# Databricks
DATABRICKS_HOST=https://your-databricks-instance.com
DATABRICKS_TOKEN=your_access_token
```

Permissions Checklist

AWS
Permissions Needed: s3:ListAllMyBuckets and s3:ListBucket.
Role: Usually AmazonS3ReadOnlyAccess is enough.

Azure Blob Storage
Identity: Use a Service Principal (App Registration).
Permissions Needed:
Reader: To list Storage Accounts.
Storage Blob Data Reader: To list containers and files.

SharePoint
Identity: App Registration.
Permissions Needed: Sites.Read.All (Application Permission) in Microsoft Graph API.
Status: Must be Granted Admin Consent in Azure Portal.

Databricks
Identity: Personal Access Token (PAT).
Permissions Needed: The user generating the token must have USE CATALOG, USE SCHEMA, and READ VOLUME on the target data.

## Running the Application

 You will need to run both the backend and frontend servers simultaneously.

### 1. Start the Backend API
From the `backend` directory:

```bash
uvicorn main:app --reload
```
The API will be available at `http://localhost:8000`.

### 2. Start the Frontend UI
From the `frontend` directory:

```bash
npm run dev
```
The application will be accessible at `http://localhost:5173` (or the port shown in your terminal).

## Using the Application

1.  **Dashboard**: Upon opening the app, you will see cards for each supported cloud provider (AWS S3, Azure, SharePoint, Databricks).
2.  **Select a Connector**: Click on a card (e.g., "AWS S3") to filter metadata specifically for that provider.
3.  Search: Use the search bar to find specific files by name or path.
4.  Filter: Once a connector is selected, you can further filter by specific buckets, containers, or volumes using the dropdown menu.
5.  Refresh Data: Click the "Refresh Data" button to fetch the latest metadata from your cloud providers.

## Troubleshooting

-   No Data Showing?
    -   Ensure your `.env` file is correctly configured with valid credentials.
    -   Check the backend terminal for any error messages regarding authentication or connection issues.
    -   If a `backend/metadata.json` file exists, the app will load data from there by default. Remove or rename it to force live fetching.

-   Connection Refused?
    -   Make sure the backend server (`uvicorn`) is running and listening on port 8000.
    -   Ensure the frontend is trying to connect to the correct backend URL.
