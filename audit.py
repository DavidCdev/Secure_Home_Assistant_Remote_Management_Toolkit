"""Audit logging for actions performed through the toolkit."""
import logging
from datetime import datetime
from pathlib import Path

logger = logging.getLogger(__name__)

AUDIT_FILE = Path("sha_rmt_audit.log")


def record(action: str, actor: str = "tool", details: dict = None):
    entry = {
        "ts": datetime.utcnow().isoformat() + "Z",
        "actor": actor,
        "action": action,
        "details": details or {}
    }
    logger.info("AUDIT %s %s", action, details)
    with AUDIT_FILE.open("a", encoding="utf-8") as f:
        f.write(str(entry) + "\n")
    return entry

