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
    "check_interval": 20,
    "timezone_change_delay": 60,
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


def get_location(api_url: str, logger: logging.Logger) -> dict | None:
    try:
        response = requests.get(api_url, timeout=10)
        response.raise_for_status()
        data = response.json()

        if not data.get("success"):
            logger.warning("Location lookup failed: %s", data.get("message", "unknown error"))
            return None

        lat = data.get("latitude")
        lon = data.get("longitude")
        if not (_valid_coord(lat, -90, 90) and _valid_coord(lon, -180, 180)):
            logger.warning("Invalid coordinates received: lat=%r lon=%r", lat, lon)
            return None

        return {
            "ip": data.get("ip"),
            "country": data.get("country"),
            "city": data.get("city"),
            "latitude": float(lat),
            "longitude": float(lon),
            "timezone": (data.get("timezone") or {}).get("id"),
            "updated_at": datetime.now(timezone.utc).isoformat(),
        }
    except (requests.RequestException, ValueError) as error:
        logger.warning("Network/parse error: %s", error)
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

    last_ip = None
    pending_ip = None
    pending_location = None
    pending_since = 0.0
    try:
        while True:
            location = get_location(config["api_url"], logger)
            if location:
                current_ip = location["ip"]
                if not current_ip:
                    pass
                elif last_ip is None:
                    last_ip = current_ip
                    process_location(location, state, bool(config["sync_timezone"]), logger)
                elif current_ip == last_ip:
                    if pending_ip is not None:
                        logger.info("IP reverted to %s before %ds delay; cancelled pending change to %s.", last_ip, change_delay, pending_ip)
                        pending_ip = None
                        pending_location = None
                else:
                    if current_ip != pending_ip:
                        pending_ip = current_ip
                        pending_location = location
                        pending_since = time.monotonic()
                        if change_delay > 0:
                            logger.info("New IP %s detected; waiting %ds for stability before syncing.", current_ip, change_delay)
                    if time.monotonic() - pending_since >= change_delay:
                        last_ip = pending_ip
                        process_location(pending_location, state, bool(config["sync_timezone"]), logger)
                        pending_ip = None
                        pending_location = None
            time.sleep(interval)
    except KeyboardInterrupt:
        logger.info("LocationSync stopping...")
    finally:
        server.shutdown()
        server.server_close()


if __name__ == "__main__":
    main()
