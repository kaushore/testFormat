import hashlib ,os, base64, html
from utils import get_access_token, insert_email_hash, upload_bytes_to_blob, graph_request
from utils import get_unread_emails, mark_As_read, generate_pdf_from_html
from config import settings, GRAPH_URL, BLOCKED_EXTENSIONS, BLOCKED_ATTACHMENT_TYPES, DEFAULT_TIMEOUT
from models import EmailHash
from .db_services import log_thread_activity, log_email_communication
from db import SessionLocal

USER_EMAIL = settings.user_email

async def extract_contents(email_id, conversation_id):
    try:
        access_token = await get_access_token()
        headers = {"Authorization": f"Bearer {access_token}"}
        url = f"{GRAPH_URL}/users/{USER_EMAIL}/messages/{email_id}/attachments"
        response = await graph_request("GET", url, headers=headers, timeout=DEFAULT_TIMEOUT)

        conversation_id_hash = str(int.from_bytes(hashlib.sha256(conversation_id.encode()).digest()[:8], 'big'))
        email_id_hash = str(int.from_bytes(hashlib.sha256(email_id.encode()).digest()[:8], 'big'))

        blob_prefix = f"email/{conversation_id_hash}/{email_id_hash}"

        if response.status_code != 200:
            raise Exception(f"Failed to fetch attachments: {response.status_code} - {response.text}")

        saved_files = []
        for attachment in response.json().get("value", []):
            filename = f"{attachment['name']}".replace(" ", "_")

            ext = os.path.splitext(filename)[1].lower()
            attachment_type = attachment.get("@odata.type")

            if attachment_type in BLOCKED_ATTACHMENT_TYPES:
                continue
            if not ext or ext in BLOCKED_EXTENSIONS:
                continue

            if attachment_type == "#microsoft.graph.fileAttachment":
                try:
                    content_b64 = attachment.get("contentBytes")
                    content_bytes = None
                    if content_b64:
                        content_bytes = base64.b64decode(content_b64)
                    else:
                        attachment_id = attachment.get("id")
                        if attachment_id:
                            raw_url = f"{GRAPH_URL}/users/{USER_EMAIL}/messages/{email_id}/attachments/{attachment_id}/$value"
                            raw_resp = await graph_request("GET", raw_url, headers=headers, timeout=DEFAULT_TIMEOUT)
                            if raw_resp.status_code == 200:
                                content_bytes = raw_resp.content

                    if not content_bytes:
                        continue

                    blob_name = f"{blob_prefix}/{filename}"
                    await upload_bytes_to_blob(content_bytes, blob_name)
                    saved_files.append(blob_name)
                except Exception as e:
                    raise Exception(f"Failed to process file attachment {filename}: {str(e)}")

        body_url = f"{GRAPH_URL}/users/{USER_EMAIL}/messages/{email_id}"
        body_response = await graph_request("GET", body_url, headers=headers, timeout=DEFAULT_TIMEOUT)

        if body_response.status_code != 200:
            raise Exception(f"Failed to fetch email body: {response.status_code} - {response.text}")
        email_body = body_response.json().get("body", {}).get("content", "")
        email_subject = body_response.json().get("subject", "No Subject")
        content_type = body_response.json().get("body", {}).get("contentType", "text")
        
        if content_type == "text":
            email_body = email_subject + "\n\n" + email_body
            email_body = html.escape(email_body)
        elif content_type == "html":
            escaped_subject = html.escape(email_subject)
            subject_html = f"<h2>{escaped_subject}</h2><hr>"
            email_body = subject_html + email_body
        
        pdf_bytes = await generate_pdf_from_html(email_body)
        pdf_blob_name = f"{blob_prefix}/email_body.pdf"
        await upload_bytes_to_blob(pdf_bytes, pdf_blob_name)
        saved_files.append(pdf_blob_name)

        await insert_email_hash(conversation_id_hash, conversation_id, type="conversation")
        await insert_email_hash(email_id_hash, email_id)

        return {"message": "Files uploaded successfully", "files": saved_files}
    except Exception as e:
        raise Exception(f"Failed to upload to blob storage: {e}")

async def fetch_and_process_emails():
    unread_emails = await get_unread_emails()
    if not unread_emails:
        return {
            "status": "No unread emails found",
            "processed": 0
        }

    uploaded_paths = []
    for email in unread_emails:
        email_id = email["id"]
        message_id = email["internetMessageId"]
        conversation_id = email["conversationId"]
        reply_to = email.get("inReplyTo", None)
        extracted_contents = await extract_contents(email_id, conversation_id)
        uploaded_paths.extend(extracted_contents.get("files", []))
        await mark_As_read(email_id)

    return {
        "message": "Emails processed successfully",
        "status": "success",
        "processed": len(uploaded_paths),
        "file_paths": uploaded_paths
    }
async def email_id_from_hash(email_id_hash: str):
    try:
        session = SessionLocal()
        email_hash = session.query(EmailHash).filter(EmailHash.hash == email_id_hash).first()
        if not email_hash:
            raise Exception("Email ID hash not found")
        return email_hash.message_id
    except Exception as e:
        session.rollback()
        raise Exception(f"Error retrieving email ID from hash: {str(e)}")
    finally:
        session.close()
