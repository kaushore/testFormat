import time
from db import SessionLocal
from models import EmailHash
from azure.storage.blob import BlobServiceClient
from config import settings

connection_string = settings.azure_blob_connection_string
container_name = settings.azure_blob_container

if not connection_string:
    raise ValueError("AZURE_BLOB_CONNECTION_STRING environment variable is required")

if not container_name:
    raise ValueError("AZURE_BLOB_CONTAINER environment variable is required")

required_parts = ["DefaultEndpointsProtocol", "AccountName", "AccountKey"]
missing_parts = []
for part in required_parts:
    if part not in connection_string:
        missing_parts.append(part)

if missing_parts:
    raise ValueError(f"Connection string is missing required parts: {missing_parts}")

try:
    blob_service_client = BlobServiceClient.from_connection_string(connection_string)
    container_client = blob_service_client.get_container_client(container_name)
except Exception as e:
    raise ValueError(f"Failed to connect to Azure Blob Storage: {str(e)}")

async def upload_bytes_to_blob(content: bytes, blob_name: str, retries: int = 3):
    for attempt in range(1, retries + 1):
        try:
            blob_client = container_client.get_blob_client(blob_name)
            blob_client.upload_blob(content, overwrite=True)
            return blob_name
        except Exception as e:
            raise Exception(f"Failed to upload blob {blob_name}: {str(e)}")
        finally:
            time.sleep(2 ** attempt)

async def insert_email_hash(hash, message_id, type="message"):
    session = SessionLocal()
    try:
        if type =="conversation":
            existing_hash = session.query(EmailHash).filter(EmailHash.hash == hash).first()
            if existing_hash:
                return {"message": "Conversation hash already exists", "error": None}
            else:
                mapping = EmailHash(hash=hash, message_id=message_id)
                session.add(mapping)
                session.commit()
                return {"message": "Conversation hash inserted successfully", "error": None}
        else:
            mapping = EmailHash(hash=hash, message_id=message_id)
            session.add(mapping)
            session.commit()
            return {"message": "Email hash inserted successfully", "error": None}
    except Exception as e:
        session.rollback()
        raise Exception(f"Error inserting email hash: {str(e)}")
    finally:
        session.close()
