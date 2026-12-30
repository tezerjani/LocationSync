import json
import re
import subprocess
import sys
from pathlib import Path

from windows.timezone_manager import _ZONES_FILE, sync_timezone as _sync_windows

_IANA_PATTERN = re.compile(r"^[A-Za-z0-9_+\-]+(?:/[A-Za-z0-9_+\-]+){1,2}$")
with _ZONES_FILE.open(encoding="utf-8") as _f:
    _KNOWN_IANA_ZONES: set[str] = set(json.load(_f).keys())


def _is_valid_iana(iana_id: str | None) -> bool:
    if not iana_id:
        return False
    cleaned = iana_id.strip()
    return bool(_IANA_PATTERN.match(cleaned)) and cleaned in _KNOWN_IANA_ZONES


def _run_cmd(args: list[str]) -> subprocess.CompletedProcess:
    return subprocess.run(args, check=True, capture_output=True, text=True)


def _sync_linux(iana_id: str) -> tuple[bool, str]:
    try:
        current = _run_cmd(["timedatectl", "show", "-p", "Timezone", "--value"]).stdout.strip()
        if current == iana_id:
            return True, f"Timezone already set: {iana_id}"
        _run_cmd(["timedatectl", "set-timezone", iana_id])
        return True, f"Timezone updated: {current} -> {iana_id}"
    except (subprocess.CalledProcessError, FileNotFoundError, OSError) as error:
        details = getattr(error, "stderr", "") or str(error)
        return False, f"Linux timezone change failed (try running with sudo/polkit): {details.strip()}"


def _sync_macos(iana_id: str) -> tuple[bool, str]:
    try:
        current_raw = _run_cmd(["systemsetup", "-gettimezone"]).stdout.strip()
        current = current_raw.split(":", 1)[-1].strip() if ":" in current_raw else current_raw
        if current == iana_id:
            return True, f"Timezone already set: {iana_id}"
        _run_cmd(["systemsetup", "-settimezone", iana_id])
        return True, f"Timezone updated: {current} -> {iana_id}"
    except (subprocess.CalledProcessError, FileNotFoundError, OSError) as error:
        details = getattr(error, "stderr", "") or str(error)
        return False, f"macOS timezone change failed (requires admin/sudo): {details.strip()}"


def sync_system_timezone(iana_id: str | None) -> tuple[bool, str]:
    if sys.platform == "win32":
        return _sync_windows(iana_id)

    if not _is_valid_iana(iana_id):
        return False, f"Invalid or unsupported IANA timezone: {iana_id}"

    cleaned = iana_id.strip()
    if sys.platform == "darwin":
        return _sync_macos(cleaned)
    if sys.platform.startswith("linux"):
        return _sync_linux(cleaned)
    return False, f"Unsupported OS platform: {sys.platform}"
