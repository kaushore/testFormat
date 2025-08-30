import requests, hashlib
from .process_email import email_id_from_hash
from config import settings, GRAPH_URL, DEFAULT_TIMEOUT
from utils import get_access_token, graph_request, upload_bytes_to_blob, insert_email_hash
from typing import Optional

def _build_ack_email_html(
    *,
    email_id: str,
    appeal_id: Optional[str] = None,
    reason: Optional[str] = None,
    provider_name: Optional[str] = None,
    claim_id: Optional[str] = None,
    patient_initials: Optional[str] = None,   # e.g., "J.D."
    date_of_service: Optional[str] = None,     # e.g., "2025-08-12"
    attachments_count: Optional[int] = None,
    response_due_days: int = 10,               # typical SLA to request missing info
    support_email: str = "appeals@trulogik.com",
    support_phone: str = "(800) 555-0100",
    portal_link: Optional[str] = None          # e.g., "https://portal.payer.example/appeals/{appeal_id}"
) -> str:
    base_styles = "margin:0;padding:0;background-color:#f7f7f9;color:#222;font-family:-apple-system,BlinkMacSystemFont,'Segoe UI',Roboto,Helvetica,Arial,sans-serif;"
    container_styles = "max-width:640px;margin:24px auto;padding:0 12px;"
    card_styles = "background:#ffffff;border:1px solid #e6e8ec;border-radius:10px;overflow:hidden;box-shadow:0 1px 2px rgba(16,24,40,0.06);"
    header_styles = "background:#0b5fff;color:#ffffff;padding:16px 20px;font-size:18px;font-weight:600;"
    body_styles = "padding:20px;line-height:1.6;font-size:15px;"
    badge_styles = "display:inline-block;background:#eef2ff;color:#3538cd;border:1px solid #c7d2fe;border-radius:999px;padding:6px 10px;font-weight:600;"
    callout_error = "margin-top:12px;padding:12px 14px;border-radius:8px;border:1px solid #fee2e2;background:#fef2f2;color:#b91c1c;"
    callout_ok = "margin-top:12px;padding:12px 14px;border-radius:8px;border:1px solid #d1fae5;background:#ecfdf5;color:#065f46;"
    list_styles = "margin:12px 0 0 0;padding-left:18px;"
    footer_styles = "padding:14px 20px;border-top:1px solid #eef0f4;background:#fafbfc;color:#667085;font-size:12px;"

    who_html = f"<p style='margin:0 0 8px 0'>Hello{f' {provider_name}' if provider_name else ''},</p>"

    details = []
    if claim_id: details.append(f"<strong>Claim ID:</strong> {claim_id}")
    if appeal_id: details.append(f"<strong>Appeal ID:</strong> {appeal_id}")
    if patient_initials: details.append(f"<strong>Patient:</strong> {patient_initials}")
    if date_of_service: details.append(f"<strong>Date of Service:</strong> {date_of_service}")
    if attachments_count is not None: details.append(f"<strong>Attachments Received:</strong> {attachments_count}")
    # details.append(f"<strong>Message ID:</strong> {email_id}")
    details_html = "<p style='margin:12px 0 0 0'>" + "<br/>".join(details) + "</p>"

    if reason and not appeal_id:
        # Unable to create appeal
        content_html = f"""
        {who_html}
        <div style="{callout_error}">
          <strong>We couldn't create an appeal from your email.</strong><br/>
          Reason: {reason}
        </div>
        <p style="margin-top:12px">Please reply to this email with the missing/updated information. Keep the original subject line to preserve threading.</p>
        <ul style="{list_styles}">
          <li>Include the claim ID and Date of Service.</li>
          <li>Attach supporting documents (EOB/ERA, clinical notes, corrected codes, etc.).</li>
          <li>Ensure attachments are readable (PDF, TIFF, or JPEG preferred).</li>
        </ul>
        <p style="margin-top:12px">If we don’t receive the required information within <strong>{response_due_days} days</strong>, the request may be closed.</p>
        {details_html}
        <p style="margin-top:12px">For assistance, contact us at <a href="mailto:{support_email}">{support_email}</a> or {support_phone}.</p>
        """
        header_text = "Appeal Intake – Action Required"
    else:
        # Appeal created
        status_line = f"<span style='{badge_styles}'>Appeal Created</span>"
        if appeal_id:
            status_line += f" <span style='margin-left:6px;{badge_styles}'>Appeal ID: {appeal_id}</span>"
        content_html = f"""
        {who_html}
        <div style="{callout_ok}">
          <strong>We received your appeal request and have created a case.</strong><br/>
          Our team will review the documentation and supporting records.
        </div>
        <hr>
        {status_line}
        {details_html}
        <p style="margin-top:12px"><strong>What happens next</strong></p>
        <ul style="{list_styles}">
          <li>We’ll review your submission and may reach out if more information is needed.</li>
          <li>Typical review time: <strong>10–15 business days</strong> (complex cases may take longer).</li>
          <li>You’ll receive a determination by email once the review is complete.</li>
        </ul>
        <p style="margin-top:12px"><strong>How to add information</strong><br/>
        Reply to this email and keep the subject line unchanged so we can auto-attach your updates to this appeal.</p>
        {"<p style='margin-top:12px'><a href='%s' style='color:#0b5fff;text-decoration:underline'>View status in the Provider Portal</a></p>" % portal_link if portal_link else ""}
        <p style="margin-top:12px">For questions, contact <a href="mailto:{support_email}">{support_email}</a> or {support_phone}.</p>
        """
        header_text = "Appeal Received – Confirmation"

    html = f"""
    <!doctype html>
    <html lang="en">
      <head>
        <meta http-equiv="Content-Type" content="text/html; charset=UTF-8" />
        <meta name="viewport" content="width=device-width, initial-scale=1.0"/>
        <title>{header_text}</title>
      </head>
      <body style="{base_styles}">
        <div style="{container_styles}">
          <div style="{card_styles}">
            <div style="{header_styles}">{header_text}</div>
            <div style="{body_styles}">
              {content_html}
              <p style="margin-top:16px;color:#667085;font-size:12px">
                Please ensure emails do not include more PHI than necessary. This message may contain protected health information (PHI). If you are not the intended recipient, please delete it and notify us immediately.
              </p>
            </div>
            <div style="{footer_styles}">
              Automated notice from the Trulogik Appeals System • Do not share beyond authorized staff.
            </div>
          </div>
        </div>
      </body>
    </html>
    """
    return html

async def send_ack_email(
    email_id_hash: str,
    appeal_id: str = None,
    reason: str = None
):
    try:
        email_id = await email_id_from_hash(email_id_hash)
        message_url = f"{GRAPH_URL}/users/{settings.user_email}/messages/{email_id}"
        
        access_token = await get_access_token()
        headers = {
            "Authorization": f"Bearer {access_token}",
            "Content-Type": "application/json"
        }

        graph_response = await graph_request("GET", message_url, headers=headers, timeout=DEFAULT_TIMEOUT)
        to_address = graph_response.json().get("from", {}).get("emailAddress", {}).get("address", None)
        if not to_address:
            raise Exception("To address not found in the email message")
        
        create_message_url = f"{GRAPH_URL}/users/{settings.user_email}/messages"
        
        if reason and not appeal_id:
            subject = "Acknowledgment of Email Receipt - Action Required"
            body = _build_ack_email_html(email_id=email_id, appeal_id=None, reason=reason)
        else:
            subject = f"Acknowledgment of Email Receipt - Appeal ID: {appeal_id}"
            body = _build_ack_email_html(email_id=email_id, appeal_id=appeal_id, reason=None)
        
        reply_data = {
            "subject": subject,
            "body": {
                "contentType": "HTML",
                "content": body
            },
            "toRecipients": [
                {
                    "emailAddress": {
                        "address": to_address
                    }
                }
            ]
        }

        draft_response = await graph_request("POST", create_message_url, headers=headers, json=reply_data, timeout=DEFAULT_TIMEOUT)
        if draft_response.status_code != 201:
            raise Exception(f"Failed to create acknowledgment email draft: {draft_response.status_code} - {draft_response.text}")
        
        send_message_id = draft_response.json().get("id")
        send_conversation_id = draft_response.json().get("conversationId")

        send_graph_url = f"{GRAPH_URL}/users/{settings.user_email}/messages/{send_message_id}/send"
        send_response = await graph_request("POST", send_graph_url, headers=headers, json=reply_data, timeout=DEFAULT_TIMEOUT)
        if send_response.status_code != 202:
            raise Exception(f"Failed to send acknowledgment email: {send_response.status_code} - {send_response.text}")
        
        
        send_message_id_hash = str(int.from_bytes(hashlib.sha256(send_message_id.encode()).digest()[:8], 'big'))
        send_conversation_id_hash = str(int.from_bytes(hashlib.sha256(send_conversation_id.encode()).digest()[:8], 'big'))
        await insert_email_hash(send_conversation_id_hash, send_message_id_hash, type="conversation")
        await insert_email_hash(send_message_id_hash, send_message_id)
        blob_url = f"email/{send_conversation_id_hash}/{send_message_id_hash}"
        await upload_bytes_to_blob(body.encode('utf-8'), blob_url)
        
        return {
            "message": "Acknowledgment email sent successfully",
            "data": {
                "appeal_id": int(appeal_id) if appeal_id else None,
                "content": "Acknowledgement email with necessary details sent to the requestor",
                "to": [to_address],
                "status_code": send_response.status_code,
                "message_id": send_message_id_hash,
                "blob_url": blob_url,
                "action": "acknowledged"
            }
        }
    except requests.RequestException as e:
        raise Exception(f"Failed to acknowledge email: {str(e)}")

async def request_more_info_email(
    appeal_id: str,
    email: str,
    body: str,
    subject: str,
    cc: list[str] = [],
    bcc: list[str] = [],
    additional_info_state: bool = False
):
    try:
        create_message_url = f"{GRAPH_URL}/users/{settings.user_email}/messages"

        access_token = await get_access_token()
        headers = {
            "Authorization": f"Bearer {access_token}",
            "Content-Type": "application/json"
        }

        body = f"""
            *** DO NOT MODIFY THIS EMAIL SUBJECT LINE AND APPEAL ID BELOW ***
            Appeal ID: {appeal_id}
            ---
            {body}
            ---
        """
        
        email_data = {
            "subject": f"{subject} - Appeal ID: {appeal_id}\n",
                "body": {
                    "contentType": "Text",
                    "content": body
                },
                "toRecipients": [
                    {
                        "emailAddress": {
                            "address": email
                        }
                    }
                ],
                "ccRecipients": [
                    {
                        "emailAddress": {
                            "address": cc_email
                        }
                    } for cc_email in cc if cc_email
                ],
                "bccRecipients": [
                    {
                        "emailAddress": {
                            "address": bcc_email
                        }
                    } for bcc_email in bcc if bcc_email
                ]
            }

        draft_response = await graph_request("POST", create_message_url, headers=headers, json=email_data, timeout=DEFAULT_TIMEOUT)
        if draft_response.status_code != 201:
            raise Exception(f"Failed to create email draft: {draft_response.status_code} - {draft_response.text}")
        
        message_id = draft_response.json().get("id")
        conversation_id = draft_response.json().get("conversationId")

        send_message_url = f"{GRAPH_URL}/users/{settings.user_email}/messages/{message_id}/send"
        send_response = await graph_request("POST", send_message_url, headers=headers, timeout=DEFAULT_TIMEOUT)
        if send_response.status_code != 202:
            raise Exception(f"Failed to send email: {send_response.status_code} - {send_response.text}")
        
        conversation_id_hash = str(int.from_bytes(hashlib.sha256(conversation_id.encode()).digest()[:8], 'big'))
        message_id_hash = str(int.from_bytes(hashlib.sha256(message_id.encode()).digest()[:8], 'big'))
        await insert_email_hash(conversation_id_hash, message_id_hash, type="conversation")
        await insert_email_hash(message_id_hash, message_id)
        blob_url = f"email/{conversation_id_hash}/{message_id_hash}/email_body.pdf"
        await upload_bytes_to_blob(body.encode('utf-8'), blob_url)
        
        return {
            "message": "Email sent successfully",
            "data": {
                "appeal_id": int(appeal_id),
                "content": "Email sent to request more information",
                "to": [email] + cc + bcc,
                "cc": cc,
                "bcc": bcc,
                "status_code": send_response.status_code,
                "message_id": message_id_hash,
                "blob_url": blob_url,
                "action": "requested_more_info"
            }
        }
    except requests.RequestException as e:
        raise Exception(f"Failed to send email: {str(e)}")
