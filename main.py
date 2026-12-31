import json
import logging
import sys
import time
from datetime import datetime, timezone
from logging.handlers import RotatingFileHandler
from pathlib import Path

import requests

from core.location_server import LocationState, start_location_server
from core.system_timezone import sync_system_timezone

BASE_DIR = Path(sys.executable).resolve().parent if getattr(sys, "frozen", False) else Path(__file__).resolve().parent
CONFIG_PATH = BASE_DIR / "config.json"

DEFAULT_CONFIG = {
    "api_url": "https://ipwho.is/",
    "fallback_api_urls": [
        "https://ipinfo.io/json",
        "https://ipapi.co/json/",
    ],
    "check_interval": 10,
    "timezone_change_delay": 20,
    "server_host": "127.0.0.1",
    "server_port": 47891,
    "sync_timezone": True,
    "log_file": "logs/app.log",
}


def load_config() -> dict:
    config = dict(DEFAULT_CONFIG)
    if CONFIG_PATH.exists():
        with CONFIG_PATH.open(encoding="utf-8") as f:
            config.update(json.load(f))
    return config


def setup_logging(log_file: str) -> logging.Logger:
    log_path = BASE_DIR / log_file
    log_path.parent.mkdir(parents=True, exist_ok=True)

    logger = logging.getLogger("LocationSync")
    logger.setLevel(logging.INFO)
    if not logger.handlers:
        formatter = logging.Formatter("%(asctime)s [%(levelname)s] %(message)s")
        file_handler = RotatingFileHandler(
            log_path, maxBytes=1_000_000, backupCount=2, encoding="utf-8"
        )
        file_handler.setFormatter(formatter)
        stream_handler = logging.StreamHandler()
        stream_handler.setFormatter(formatter)
        logger.addHandler(file_handler)
        logger.addHandler(stream_handler)
    return logger


def _valid_coord(value, min_val: float, max_val: float) -> bool:
    return isinstance(value, (int, float)) and not isinstance(value, bool) and min_val <= value <= max_val


def _parse_location_payload(data: dict) -> dict | None:
    if data.get("success") is False or data.get("error") is True:
        return None

    lat = data.get("latitude")
    lon = data.get("longitude")
    if (lat is None or lon is None) and isinstance(data.get("loc"), str) and "," in data["loc"]:
        try:
            lat_s, lon_s = data["loc"].split(",", 1)
            lat, lon = float(lat_s), float(lon_s)
        except ValueError:
            return None

    if not (_valid_coord(lat, -90, 90) and _valid_coord(lon, -180, 180)):
        return None

    tz_raw = data.get("timezone")
    tz_id = tz_raw.get("id") if isinstance(tz_raw, dict) else tz_raw
    ip = data.get("ip")
    if not ip:
        return None

    return {
        "ip": ip,
        "country": data.get("country") or data.get("country_name"),
        "city": data.get("city"),
        "latitude": float(lat),
        "longitude": float(lon),
        "timezone": tz_id,
        "updated_at": datetime.now(timezone.utc).isoformat(),
    }


def get_location(api_urls: list[str], logger: logging.Logger) -> dict | None:
    for url in api_urls:
        try:
            response = requests.get(url, timeout=4)
            response.raise_for_status()
            parsed = _parse_location_payload(response.json())
            if parsed:
                return parsed
            logger.warning("Location lookup failed or incomplete from %s", url)
        except (requests.RequestException, ValueError) as error:
            logger.warning("Network/parse error (%s): %s", url, error)
    return None


def process_location(location: dict, state: LocationState, do_sync_tz: bool, logger: logging.Logger) -> None:
    state.update(location)
    logger.info(
        "New IP detected | IP=%s | %s, %s | lat=%.6f lon=%.6f | tz=%s",
        location["ip"],
        location["city"],
        location["country"],
        location["latitude"],
        location["longitude"],
        location["timezone"],
    )

    if do_sync_tz:
        ok, message = sync_system_timezone(location["timezone"])
        if ok:
            logger.info("System TZ [OK]: %s", message)
        else:
            logger.error("System TZ [ERROR]: %s", message)


def main() -> None:
    config = load_config()
    logger = setup_logging(config["log_file"])

    host = config["server_host"]
    if host != "127.0.0.1":
        logger.warning("Overriding server_host '%s' to '127.0.0.1' for local-only access.", host)
        host = "127.0.0.1"
    port = int(config["server_port"])
    interval = max(5, int(config["check_interval"]))
    change_delay = max(0, int(config["timezone_change_delay"]))

    state = LocationState()
    server = start_location_server(host, port, state)
    logger.info(
        "LocationSync started (local API: http://%s:%d/location, interval: %ds, change delay: %ds)",
        host,
        port,
        interval,
        change_delay,
    )

    api_urls = [config["api_url"], *config.get("fallback_api_urls", [])]
    last_ip = None
    last_tz = None
    pending_tz = None
    pending_since = 0.0
    try:
        while True:
            location = get_location(api_urls, logger)
            if location:
                current_ip = location["ip"]
                current_tz = location["timezone"]
                if not current_ip:
                    pass
                elif last_tz is None:
                    last_ip = current_ip
                    last_tz = current_tz
                    process_location(location, state, bool(config["sync_timezone"]), logger)
                elif current_tz == last_tz:
                    if pending_tz is not None:
                        logger.info(
                            "Timezone reverted to %s before %ds delay; cancelled pending change to %s.",
                            last_tz,
                            change_delay,
                            pending_tz,
                        )
                        pending_tz = None
                    if current_ip != last_ip:
                        last_ip = current_ip
                        state.update(location)
                else:
                    if current_tz != pending_tz:
                        pending_tz = current_tz
                        pending_since = time.monotonic()
                        if change_delay > 0:
                            logger.info(
                                "New timezone %s (IP %s) detected; waiting %ds for stability before syncing.",
                                current_tz,
                                current_ip,
                                change_delay,
                            )
                    if time.monotonic() - pending_since >= change_delay:
                        last_ip = current_ip
                        last_tz = current_tz
                        process_location(location, state, bool(config["sync_timezone"]), logger)
                        pending_tz = None
            time.sleep(interval)
    except KeyboardInterrupt:
        logger.info("LocationSync stopping...")
    finally:
        server.shutdown()
        server.server_close()


if __name__ == "__main__":
    main()
