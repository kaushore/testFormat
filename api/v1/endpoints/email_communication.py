from schemas import MoreInfoEmailSchema, EmailAckSchema, InvalidEmailSchema, MessageResponse
from services import log_email_communication, request_more_info_email, send_ack_email
from fastapi import APIRouter, HTTPException
from fastapi.responses import JSONResponse

communication_router = APIRouter()

@communication_router.post("/send", response_model=MessageResponse)
async def send_email(email_data: MoreInfoEmailSchema):
    try:
        response = await request_more_info_email(
            **email_data.dict()
        )
        data_into_db = response["data"]
        await log_email_communication(
            appeal_id=data_into_db.get("appeal_id"),
            content=data_into_db.get("content"),
            sent_to=data_into_db.get("to"),
            cc=data_into_db.get("cc"),
            bcc=data_into_db.get("bcc"),
            status_code=data_into_db.get("status_code"),
            message_id=data_into_db.get("message_id"),
            action=data_into_db.get("action"),
            blob_url=data_into_db.get("blob_url")
        )
        return JSONResponse(content=response, status_code=200)
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=str(e)
        )
    
@communication_router.post("/acknowledge", response_model=MessageResponse)
async def acknowledge_email(email_ack: EmailAckSchema):
    try:
        response = await send_ack_email(
            **email_ack.dict()
        )
        data_into_db = response["data"]
        await log_email_communication(
            appeal_id=data_into_db.get("appeal_id"),
            content=data_into_db.get("content"),
            sent_to=data_into_db.get("to"),
            cc=data_into_db.get("cc"),
            bcc=data_into_db.get("bcc"),
            status_code=data_into_db.get("status_code"),
            message_id=data_into_db.get("message_id"),
            action=data_into_db.get("action"),
            blob_url=data_into_db.get("blob_url")
        )
        await log_email_communication(
            appeal_id=data_into_db.get("appeal_id"),
            content="Request to create appeal via email",
            sent_to=["appeals@trulogik.com"],
            status_code=200,
            message_id=email_ack.email_id_hash,
            action="Appeal ingested"
        )
        return JSONResponse(content=response, status_code=200)
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=str(e)
        )

@communication_router.post("/invalid-appeal", response_model=MessageResponse)
async def invalid_email(invalid_email: InvalidEmailSchema):
    try:
        response = await send_ack_email(
            **invalid_email.dict()
        )
        data_into_db = response["data"]
        await log_email_communication(
            appeal_id=data_into_db.get("appeal_id"),
            content=data_into_db.get("content"),
            sent_to=data_into_db.get("to"),
            cc=data_into_db.get("cc"),
            bcc=data_into_db.get("bcc"),
            status_code=data_into_db.get("status_code"),
            message_id=data_into_db.get("message_id"),
            action=data_into_db.get("action")
        )
        return JSONResponse(content=response, status_code=200)
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=str(e)
        )
