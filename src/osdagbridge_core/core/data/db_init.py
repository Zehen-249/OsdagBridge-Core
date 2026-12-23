"""
Database initialization and self-healing utilities for OsdagBridge Core.

Ensures that the OsdagBridge Core SQLite database exists and is populated with
tables from the bundled SQL file upon startup.
"""

from contextlib import closing
from pathlib import Path
import sqlite3
import logging
import os
import zlib

from osdagbridge_core.core.utils.user_paths import DATABASE_PATH

logger = logging.getLogger("osdagbridge_core.db_init")


def ensure_osdagbridge_db() -> bool:
    """Build the OsdagBridge Core Intg_osdag.sqlite database, or rebuild it when the bundled .sql changes.

    Returns True if the database is available and valid, False otherwise.
    """
    try:
        # Use direct filesystem navigation relative to this file.
        # Avoid importlib.resources.files() here to prevent 'OrphanPath' errors
        # when package aliases or non-standard directory structures are used.
        resource_dir = Path(__file__).resolve().parent / "ResourceFiles"
        sql_resource = resource_dir / "Intg_osdag.sql"

        if not sql_resource.is_file():
            logger.warning("OsdagBridge Intg_osdag.sql not found in package resources.")
            return False

        sql_content = sql_resource.read_text(encoding="utf-8")
        version = (zlib.crc32(sql_content.encode("utf-8")) & 0x7FFFFFFF) or 1  # 0 is a new database's user_version
        try:
            with closing(sqlite3.connect(DATABASE_PATH)) as conn:
                if conn.execute("PRAGMA user_version").fetchone()[0] == version:
                    return True
        except sqlite3.DatabaseError:
            pass  # unreadable: rebuild

        # Build beside the target and swap in, so a failed build never leaves a broken database
        tmp = DATABASE_PATH.with_name(f"Intg_osdag.{os.getpid()}.tmp")
        try:
            with closing(sqlite3.connect(tmp)) as conn:
                conn.executescript(f"{sql_content}\nPRAGMA user_version = {version};")
            os.replace(tmp, DATABASE_PATH)
        finally:
            tmp.unlink(missing_ok=True)
        logger.info(f"Initialized OsdagBridge SQLite database at {DATABASE_PATH}")
        return True
    except Exception as e:
        logger.warning(f"Could not initialize OsdagBridge database: {e}")
        return False


def ensure_all_databases() -> None:
    """Ensure the OsdagBridge Core database is initialized."""
    ensure_osdagbridge_db()
