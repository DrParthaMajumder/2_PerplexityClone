import logging
import os
import sys
from datetime import datetime
from logging.handlers import RotatingFileHandler
from pathlib import Path
from typing import Optional


def _parse_level(value: str, default: int = logging.INFO) -> int:
    v = (value or "").strip().upper()
    if not v:
        return default
    return getattr(logging, v, default)


def setup_logging(
    *,
    level: Optional[str] = None,
    log_file: Optional[str] = None,
    max_bytes: Optional[int] = None,
    backup_count: Optional[int] = None,
) -> None:
    """Configure application-wide logging.

    Environment variables (if args are not provided):
    - LOG_LEVEL: DEBUG|INFO|WARNING|ERROR|CRITICAL (default: INFO)
    - LOG_FILE: optional file path to write logs (default: auto-create timestamped file)
    - LOG_TO_CONSOLE: 1|true|yes to enable console logging, 0|false|no to disable (default: 1)
    - LOG_CONSOLE_LEVEL: DEBUG|INFO|WARNING|ERROR|CRITICAL (default: WARNING)
    - LOG_MAX_BYTES: max size for rotating file handler (default: 1_000_000)
    - LOG_BACKUP_COUNT: number of rotated files to keep (default: 3)
    """

    env_level = os.getenv("LOG_LEVEL")
    env_file = os.getenv("LOG_FILE")
    env_console = os.getenv("LOG_TO_CONSOLE")
    env_console_level = os.getenv("LOG_CONSOLE_LEVEL")
    env_max = os.getenv("LOG_MAX_BYTES")
    env_backup = os.getenv("LOG_BACKUP_COUNT")

    chosen_level = _parse_level(level or env_level or "", default=logging.INFO)
    chosen_console_level = _parse_level(env_console_level or "", default=logging.WARNING)
    chosen_file = (log_file or env_file or "").strip() or None

    try:
        chosen_max = int(max_bytes if max_bytes is not None else (env_max or "1000000"))
    except Exception:
        chosen_max = 1_000_000

    try:
        chosen_backup = int(backup_count if backup_count is not None else (env_backup or "3"))
    except Exception:
        chosen_backup = 3

    root = logging.getLogger()
    root.setLevel(chosen_level)

    fmt = logging.Formatter(
        fmt="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )

    for h in list(root.handlers):
        root.removeHandler(h)

    console_val = (env_console or "1").strip().lower()
    enable_console = console_val not in {"0", "false", "no", "off"}

    if enable_console:
        stream_handler = logging.StreamHandler(stream=sys.stdout)
        stream_handler.setLevel(chosen_console_level)
        stream_handler.setFormatter(fmt)
        root.addHandler(stream_handler)

    if not chosen_file:
        logs_dir = Path(__file__).resolve().parent / "logs"
        logs_dir.mkdir(parents=True, exist_ok=True)
        ts = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
        chosen_file = str(logs_dir / f"{ts}_app.log")

    file_handler = RotatingFileHandler(
        chosen_file,
        maxBytes=chosen_max,
        backupCount=chosen_backup,
        encoding="utf-8",
    )
    file_handler.setLevel(chosen_level)
    file_handler.setFormatter(fmt)
    root.addHandler(file_handler)
