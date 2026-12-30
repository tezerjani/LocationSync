import json
import subprocess
import sys
from pathlib import Path

_RESOURCE_ROOT = Path(getattr(sys, "_MEIPASS", Path(__file__).resolve().parent.parent))
_ZONES_FILE = _RESOURCE_ROOT / "windows" / "windows_zones.json"
with _ZONES_FILE.open(encoding="utf-8") as _f:
    _IANA_TO_WINDOWS: dict[str, str] = json.load(_f)

_VALID_WINDOWS_ZONES: set[str] = set(_IANA_TO_WINDOWS.values())
_NO_WINDOW = getattr(subprocess, "CREATE_NO_WINDOW", 0)


def iana_to_windows(iana_id: str | None) -> str | None:
    if not iana_id:
        return None
    return _IANA_TO_WINDOWS.get(iana_id.strip())


def get_current_timezone() -> str:
    result = subprocess.run(
        ["tzutil", "/g"],
        check=True,
        capture_output=True,
        text=True,
        creationflags=_NO_WINDOW,
    )
    return result.stdout.strip()


def set_timezone(windows_tz: str) -> None:
    if windows_tz not in _VALID_WINDOWS_ZONES:
        raise ValueError(f"Unsupported Windows timezone: {windows_tz}")
    subprocess.run(
        ["tzutil", "/s", windows_tz],
        check=True,
        capture_output=True,
        text=True,
        creationflags=_NO_WINDOW,
    )


def sync_timezone(iana_id: str | None) -> tuple[bool, str]:
    windows_tz = iana_to_windows(iana_id)
    if not windows_tz:
        return False, f"No Windows timezone mapping for IANA ID: {iana_id}"

    try:
        current = get_current_timezone()
        if current == windows_tz:
            return True, f"Timezone already set: {windows_tz}"
        set_timezone(windows_tz)
        return True, f"Timezone updated: {current} -> {windows_tz}"
    except (subprocess.CalledProcessError, OSError, ValueError) as error:
        details = getattr(error, "stderr", "") or str(error)
        return False, f"Failed to set timezone '{windows_tz}': {details.strip()}"
