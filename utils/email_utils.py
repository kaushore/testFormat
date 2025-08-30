from config import settings, GRAPH_URL, DEFAULT_TIMEOUT
from .graph_api_auth import get_access_token
from db import SessionLocal
from .graph_api_client import graph_request
from playwright.async_api import async_playwright

async def get_unread_emails():
    access_token = await get_access_token()
    headers = {
        "Authorization": f"Bearer {access_token}",
        "Content-Type": "application/json"
    }

    url = f"{GRAPH_URL}/users/{settings.user_email}/mailFolders/inbox/messages?$filter=isRead eq false&$top=50&$select=id,internetMessageId,conversationId,isRead"
    emails = []
    while url:
        response = await graph_request("GET", url, timeout=DEFAULT_TIMEOUT, headers=headers)
        if response.status_code != 200:
            raise Exception(f"Failed to fetch unread emails: {response.status_code} - {response.text}")
        payload = response.json()
        emails.extend(payload.get("value", []))
        url = payload.get("@odata.nextLink")
    return emails

async def mark_As_read(email_id):
    access_token = await get_access_token()
    headers = {
        "Authorization": f"Bearer {access_token}",
        "Content-Type": "application/json"
    }

    url = f"{GRAPH_URL}/users/{settings.user_email}/messages/{email_id}"
    data = {
        "isRead": True
    }
    response = await graph_request("PATCH", url, headers=headers, json=data, timeout=DEFAULT_TIMEOUT)
    if response.status_code != 200:
        raise Exception(f"Failed to mark message as read: {response.status_code} - {response.text}")
