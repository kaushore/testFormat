import httpx
from .graph_api_auth import get_access_token
from config import DEFAULT_TIMEOUT
from typing import Tuple
from requests import Session
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

async def get_graph_session() -> Session:
    retry_strategy = Retry(
        total=5,
        backoff_factor=0.5,
        status_forcelist=[429, 500, 502, 503, 504],
        allowed_methods=["GET", "POST", "PATCH"],
        respect_retry_after_header=True,
    )
    adapter = HTTPAdapter(max_retries=retry_strategy)

    session = Session()
    session.mount("https://", adapter)
    session.mount("http://", adapter)
    return session

async def graph_request(method: str, url: str, timeout: Tuple[int, int] = DEFAULT_TIMEOUT, **kwargs):
    headers = kwargs.pop("headers", {}) or {}
    access_token = await get_access_token()
    headers["Authorization"] = f"Bearer {access_token}"
    headers.setdefault("Content-Type", "application/json")
    async with httpx.AsyncClient(timeout=timeout) as client:
        return await client.request(method=method, url=url, headers=headers, **kwargs)
