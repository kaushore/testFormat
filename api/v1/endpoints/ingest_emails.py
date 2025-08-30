import logging, requests
from services import fetch_and_process_emails
from schemas import FetchEmailsResponse
from config import settings
from fastapi import APIRouter, HTTPException, BackgroundTasks
from fastapi.responses import JSONResponse

email_ingestion_router = APIRouter()

logger = logging.getLogger(__name__)

@email_ingestion_router.get("/sync-inbox", response_model=FetchEmailsResponse)
async def fetch_emails(background_tasks: BackgroundTasks):
    uploaded_files = []
    message_ids = set()
    try:
        while(True):
            result = await fetch_and_process_emails()
            if not result['processed']:
                break
            file_paths = result.get("file_paths", [])
            for file_path in file_paths:
                if file_path:
                    message_ids.add(file_path.split("/")[2])
            uploaded_files.extend(file_paths)

            if uploaded_files:
                ml_agent_endpoint = f"{settings.ml_agent_base_url}/agent/run"
                background_tasks.add_task(
                    requests.post, 
                    ml_agent_endpoint, 
                    json={"files": uploaded_files}
                )
        
        return JSONResponse(content={
                "message": "Emails processed successfully", 
                "files": uploaded_files,
                "processed_files_count": len(uploaded_files),
                "processed_emails_count": len(message_ids),
                "message_ids": list(message_ids)
            }, status_code=200)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
