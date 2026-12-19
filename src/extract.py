import logging
import os
import tree as t
import requests
from dotenv import load_dotenv
from pathlib import Path

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
)
logger = logging.getLogger(__name__)

ENV_PATH = t.CONFIG_DIR / '.env'
RAW_CSV_PATH = t.RAW_DIR / 'BaseDP.csv'


def count_lines(text: str) -> int:
    return len(text.splitlines())


def extract_raw_csv() -> Path | None:
    load_dotenv(ENV_PATH)
    url = os.getenv("URL_DOWNLOAD")
    if not url:
        logger.error("URL_DOWNLOAD not found in %s", ENV_PATH)
        return None

    logger.info("Downloading CSV from URL_DOWNLOAD...")
    try:
        response = requests.get(url, timeout=60)
        response.raise_for_status()
    except requests.RequestException as exc:
        logger.error("Failed to download CSV: %s", exc)
        return None

    new_content = response.content
    new_lines = len(new_content.splitlines())

    if RAW_CSV_PATH.exists():
        try:
            with RAW_CSV_PATH.open("rb") as f:
                old_lines = sum(1 for _ in f)
        except OSError as exc:
            logger.error("Failed to read existing file %s: %s", RAW_CSV_PATH, exc)
            return None
    else:
        old_lines = 0

    logger.info("Line comparison — existing: %d | downloaded: %d", old_lines, new_lines)

    if new_lines > old_lines:
        try:
            RAW_CSV_PATH.parent.mkdir(parents=True, exist_ok=True)
            RAW_CSV_PATH.write_bytes(new_content)
            logger.info("Updated %s (%d -> %d lines)", RAW_CSV_PATH, old_lines, new_lines)
            return RAW_CSV_PATH
        except OSError as exc:
            logger.error("Failed to write %s: %s", RAW_CSV_PATH, exc)
            return None

    logger.info("No new lines found. Keeping existing %s", RAW_CSV_PATH)
    return None


if __name__ == "__main__":
    extract_raw_csv()
