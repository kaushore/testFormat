from fastapi import APIRouter
from .endpoints import azure_blob_router, communication_router, email_ingestion_router

router = APIRouter()

router.include_router(azure_blob_router, prefix="/azure-blob", tags=["Azure Blob"])
router.include_router(communication_router, prefix="/email-communication", tags=["Email Communication"])
router.include_router(email_ingestion_router, prefix="/email-ingestion", tags=["Email Ingestion"])