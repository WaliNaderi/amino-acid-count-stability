"""Download regulatory drug-label PDFs listed in data_manifest.csv.

Reads data_manifest.csv and downloads each PDF whose source_url is set into
data/raw_pdfs/. Rows with an empty source_url are skipped. Failed downloads
are recorded in download_log.csv.

Designed for Windows. Includes a standard browser User-Agent header and
retry/timeout handling so regulatory servers (tga.gov.au, medsinfo.com.au,
pdf.hres.ca) do not block automated requests.
"""

from __future__ import annotations

import csv
import logging
import sys
import time
from pathlib import Path
import ssl
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

MANIFEST = Path("data_manifest.csv")
OUTPUT_DIR = Path("data") / "raw_pdfs"
LOG_FILE = Path("download_log.csv")

USER_AGENT = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
    "AppleWebKit/537.36 (KHTML, like Gecko) "
    "Chrome/124.0.0.0 Safari/537.36"
)

TIMEOUT_SECONDS = 30
MAX_RETRIES = 3
RETRY_BACKOFF_SECONDS = 2

# Unverified SSL context for Windows environments where the local certificate
# store may be incomplete and regulatory servers use self-signed certs.
# Only used if the default verified context fails.
UNVERIFIED_SSL_CONTEXT = ssl.create_default_context()
UNVERIFIED_SSL_CONTEXT.check_hostname = False
UNVERIFIED_SSL_CONTEXT.verify_mode = ssl.CERT_NONE


def setup_logging() -> None:
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s %(levelname)s %(message)s",
        handlers=[logging.StreamHandler(sys.stdout)],
    )


def read_manifest(path: Path) -> list[dict]:
    with path.open(newline="", encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


def download_one(url: str, dest: Path) -> bool:
    """Download a single URL to dest. Returns True on success."""
    req = Request(url, headers={"User-Agent": USER_AGENT})
    last_error: str = ""
    for attempt in range(1, MAX_RETRIES + 1):
        for context_label, context in (
            ("verified", None),
            ("unverified", UNVERIFIED_SSL_CONTEXT),
        ):
            try:
                with urlopen(
                    req, timeout=TIMEOUT_SECONDS, context=context
                ) as resp:
                    data = resp.read()
                dest.write_bytes(data)
                if context_label == "unverified":
                    logging.warning(
                        "downloaded %s with unverified SSL context", url
                    )
                return True
            except HTTPError as exc:
                last_error = f"HTTP {exc.code}: {exc.reason}"
                logging.warning(
                    "attempt %d/%d (%s SSL) failed for %s: %s",
                    attempt,
                    MAX_RETRIES,
                    context_label,
                    url,
                    last_error,
                )
            except URLError as exc:
                last_error = f"URL error: {exc.reason}"
                logging.warning(
                    "attempt %d/%d (%s SSL) failed for %s: %s",
                    attempt,
                    MAX_RETRIES,
                    context_label,
                    url,
                    last_error,
                )
            except Exception as exc:  # noqa: BLE001
                last_error = f"unexpected: {exc}"
                logging.warning(
                    "attempt %d/%d (%s SSL) failed for %s: %s",
                    attempt,
                    MAX_RETRIES,
                    context_label,
                    url,
                    last_error,
                )
        if attempt < MAX_RETRIES:
            time.sleep(RETRY_BACKOFF_SECONDS * attempt)
    logging.error("gave up on %s after %d attempts: %s", url, MAX_RETRIES, last_error)
    return False


def main() -> None:
    setup_logging()
    if not MANIFEST.exists():
        logging.error("manifest not found: %s", MANIFEST)
        sys.exit(1)

    rows = read_manifest(MANIFEST)
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    log_rows: list[dict] = []
    downloaded = skipped = failed = 0

    for row in rows:
        drug_id = row["drug_id"]
        url = (row.get("source_url") or "").strip()
        filename = (row.get("local_filename") or f"{drug_id}.pdf").strip()
        dest = OUTPUT_DIR / filename

        if not url:
            skipped += 1
            logging.info("skip %s: no source_url", drug_id)
            log_rows.append(
                {
                    "drug_id": drug_id,
                    "filename": filename,
                    "status": "skipped",
                    "reason": "empty source_url",
                }
            )
            continue

        if dest.exists():
            skipped += 1
            logging.info("skip %s: already exists (%s)", drug_id, dest)
            log_rows.append(
                {
                    "drug_id": drug_id,
                    "filename": filename,
                    "status": "skipped",
                    "reason": "already exists",
                }
            )
            continue

        ok = download_one(url, dest)
        if ok:
            downloaded += 1
            logging.info("downloaded %s -> %s", drug_id, dest)
            log_rows.append(
                {"drug_id": drug_id, "filename": filename, "status": "downloaded", "reason": ""}
            )
        else:
            failed += 1
            log_rows.append(
                {
                    "drug_id": drug_id,
                    "filename": filename,
                    "status": "failed",
                    "reason": "download failed after retries",
                }
            )

    with LOG_FILE.open("w", newline="", encoding="utf-8-sig") as f:
        writer = csv.DictWriter(
            f, fieldnames=["drug_id", "filename", "status", "reason"]
        )
        writer.writeheader()
        writer.writerows(log_rows)

    logging.info(
        "done: downloaded=%d skipped=%d failed=%d total=%d",
        downloaded,
        skipped,
        failed,
        len(rows),
    )
    logging.info("log written to %s", LOG_FILE)


if __name__ == "__main__":
    main()
