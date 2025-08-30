from config import settings
from db import SessionLocal
from schemas import MessageResponse
from azure.storage.blob import BlobServiceClient
from fastapi import APIRouter, HTTPException
from fastapi.responses import JSONResponse
from sqlalchemy import text

azure_blob_router = APIRouter()

@azure_blob_router.get("/empty", response_model=MessageResponse)
async def empty_blob():
    session = SessionLocal()
    blob_service_client = BlobServiceClient.from_connection_string(settings.azure_blob_connection_string)
    container_client = blob_service_client.get_container_client(settings.azure_blob_container)
    try:
        blob_list = container_client.list_blobs(name_starts_with="email/")
        for blob in blob_list:
            container_client.delete_blob(blob.name)
        session.execute(text("TRUNCATE TABLE appeal CASCADE"))
        session.execute(text("TRUNCATE TABLE email_hash CASCADE"))
        session.execute(text("TRUNCATE TABLE communication CASCADE"))
        session.commit()
        return JSONResponse(content={"message": "All blobs in 'email/' directory have been deleted."}, status_code=200)
    except Exception as e:
        session.rollback()
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        session.close()
