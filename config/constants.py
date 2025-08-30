from typing import Tuple

GRAPH_URL = "https://graph.microsoft.com/v1.0"
BLOCKED_EXTENSIONS = ['.eml', '.ics', '.msg', '.dat', '.winmail.dat']
BLOCKED_ATTACHMENT_TYPES = ["#microsoft.graph.itemAttachment"]
DEFAULT_TIMEOUT: Tuple[int, int] = (5, 30)  # (connect, read)
