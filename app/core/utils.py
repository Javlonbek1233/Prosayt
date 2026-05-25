import logging
from datetime import datetime
from app.core.config import settings

logger = logging.getLogger("oceannexus")
logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")


def clean_html(text: str) -> str:
    return text.replace("<", "&lt;").replace(">", "&gt;")


def format_timestamp(ts: datetime) -> str:
    return ts.strftime("%Y-%m-%d %H:%M")


def create_token_payload(user_id: int, email: str, token_type: str):
    return {"sub": str(user_id), "email": email, "type": token_type}


def log_event(event_name: str, detail: str) -> None:
    logger.info(f"EVENT {event_name}: {detail}")
