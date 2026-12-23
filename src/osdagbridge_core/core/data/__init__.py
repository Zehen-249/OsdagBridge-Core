"""Data package for OsdagBridge Core."""
from .db_init import ensure_all_databases, ensure_osdagbridge_db

__all__ = [
    "ensure_all_databases",
    "ensure_osdagbridge_db",
]
