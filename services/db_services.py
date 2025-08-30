import uuid
from db import SessionLocal
from models import Communication, EmailThread, Attachments
from datetime import datetime
    
async def log_email_communication(
    content: str,
    sent_to: list,
    appeal_id: int = None,
    cc: list = None,
    bcc: list = None,
    status_code: int = 200,
    message_id: str = None,
    action: str = None,
    blob_url: str = None
):
    db_session = SessionLocal()
    try:
        communication = Communication(
            appeal_id=appeal_id,
            content=content,
            sent_to=str(sent_to),
            cc=str(cc) or "[]",
            bcc=str(bcc) or "[]",
            status_code=status_code,
            message_id=message_id,
            action=action
        )
        db_session.add(communication)

        if blob_url and appeal_id:
            name = blob_url.split("/")[-1]
            attachment = Attachments(
                appeal_id=appeal_id,
                blob_url=blob_url,
                date_created=datetime.utcnow(),
                message_id=message_id,
                attachment_type_id=1,
                name=name
            )
            db_session.add(attachment)

        db_session.commit()
    except Exception as e:
        db_session.rollback()
        raise Exception(f"Failed to log email communication: {str(e)}")
    finally:
        db_session.close()

async def log_thread_activity(
    email_id: str,
    conversation_id,
    internet_message_id,
    in_reply_to: str = None
):
    session = SessionLocal()
    try:
        thread_entry = EmailThread(
            id=str(uuid.uuid4()),
            conversationId=conversation_id,
            emailId=email_id,
            internetMessageId=internet_message_id,
            inReplyTo=in_reply_to
        )
        session.add(thread_entry)
        session.commit()
    except Exception as e:
        session.rollback()
        raise Exception(f"Failed to log thread activity: {str(e)}")
    finally:
        session.close()
