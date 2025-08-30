from msal import ConfidentialClientApplication
from msal.token_cache import SerializableTokenCache
from config import settings

_SCOPES = ["https://graph.microsoft.com/.default"]
_TOKEN_CACHE = SerializableTokenCache()

client_secret = settings.secret_client.get_secret(settings.client_secret).value
_MSAL_APP = ConfidentialClientApplication(
    client_id=settings.client_id,
    authority=f"https://login.microsoftonline.com/{settings.tenant_id}",
    client_credential=client_secret,
    token_cache=_TOKEN_CACHE,
)


async def get_access_token() -> str:
    result = _MSAL_APP.acquire_token_silent(scopes=_SCOPES, account=None)
    if not result:
        result = _MSAL_APP.acquire_token_for_client(scopes=_SCOPES)

    access_token = result.get("access_token")
    if not access_token:
        raise Exception(result.get("error_description", "Failed to obtain access token"))
    return access_token