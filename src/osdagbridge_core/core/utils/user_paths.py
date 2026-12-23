"""Paths OsdagBridge writes to at runtime, kept in a per-user folder because the install folder may be read-only.

    <USER_DIR>/                    %LOCALAPPDATA%/.osdagbridge on Windows, ~/.osdagbridge elsewhere
        database/                  Intg_osdag.sqlite
        cache/
            matplotlib/            MPLCONFIGDIR
            cad_images/            CAD views for reports
            map_tiles/             desktop, see osdagbridge_desktop/ui/utils/user_paths.py
            report_previews/       desktop
        logs/                      desktop
        dev_dumps/                 debug output, only with dev / dump_json on
"""
import os
import sys
from pathlib import Path

if sys.platform == "win32":
    USER_DIR = Path(os.environ.get("LOCALAPPDATA") or Path.home() / "AppData" / "Local") / ".osdagbridge"
else:
    USER_DIR = Path.home() / ".osdagbridge"

DATABASE_PATH = USER_DIR / "database" / "Intg_osdag.sqlite"
CACHE_DIR = USER_DIR / "cache"
MATPLOTLIB_DIR = CACHE_DIR / "matplotlib"
CAD_IMAGES_DIR = CACHE_DIR / "cad_images"
DEV_DUMPS_DIR = USER_DIR / "dev_dumps"

DATABASE_PATH.parent.mkdir(parents=True, exist_ok=True)
# matplotlib reads this only on its first import
os.environ.setdefault("MPLCONFIGDIR", str(MATPLOTLIB_DIR))
