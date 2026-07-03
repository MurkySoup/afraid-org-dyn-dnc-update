#!/usr/bin/env python3
# Linter: ruff check afraid.org.dyndns.py --extend-select F,B,UP


"""
FreeDNS Afraid.org Dynamic DNS Updater, Version 2.1
Last Update: 02 July 2026

This script replicates the behavior of a typical FreeDNS update shell script,
with enhancements:

- Random startup delay (2–7 seconds)
- HTTP update request to FreeDNS endpoint
- Captures full response body (not just HTTP status code)
- Structured output for downstream analysis (includes ISO 8601/RFC 3339 timestamps)
- Handling of credentials via CLI or 'FREEDNS_KEY' environment variables
"""


from __future__ import annotations
import argparse
import json
import os
import random
import sys
import time
from datetime import UTC, datetime
from dataclasses import dataclass, asdict
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen


FREEDNS_ENDPOINT = "https://freedns.afraid.org/dynamic/update.php"


@dataclass(frozen=True)
class UpdateResult:
    """
    Represents the result of a FreeDNS update request.
    """

    timestamp: str
    fqdn: str | None
    url: str
    status_code: int | None
    response_body: str
    success: bool
    error: str | None


class FreeDNSUpdater:
    """
    Client for updating FreeDNS dynamic DNS records.
    """

    def __init__(self, key: str, fqdn: str | None = None, timeout: int = 15) -> None:
        """
        Initialize the updater.

        Args:
            key: FreeDNS update key/token.
            fqdn: Optional fully qualified domain name (for metadata only).
            timeout: HTTP timeout in seconds.
        """
        self.key = key.strip()
        self.fqdn = fqdn
        self.timeout = timeout

    def build_url(self) -> str:
        """
        Construct the FreeDNS update URL.

        Returns:
            Full update URL.
        """
        return f"{FREEDNS_ENDPOINT}?{self.key}"

    def update(self) -> UpdateResult:
        """
        Perform the update request.

        Returns:
            UpdateResult containing status code, response body, and metadata.
        """
        url = self.build_url()
        request = Request(
            url=url,
            method="GET",
            headers={
                "User-Agent": "FreeDNS-Updater/2.1 (+Python urllib)",
                "Accept": "*/*",
            },
        )

        try:
            with urlopen(request, timeout=self.timeout) as response:
                status_code = getattr(response, "status", 200)
                body_bytes = response.read()
                body = body_bytes.decode("utf-8", errors="replace")

                return UpdateResult(
                    timestamp=datetime.now(UTC).isoformat().replace("+00:00", "Z"),
                    fqdn=self.fqdn,
                    url=url,
                    status_code=status_code,
                    response_body=body,
                    success=200 <= status_code < 300,
                    error=None,
                )

        except HTTPError as e:
            try:
                body = e.read().decode("utf-8", errors="replace")
            except Exception:
                body = ""

            return UpdateResult(
                timestamp=datetime.now(UTC).isoformat().replace("+00:00", "Z"),
                fqdn=self.fqdn,
                url=url,
                status_code=e.code,
                response_body=body,
                success=False,
                error=str(e),
            )

        except URLError as e:
            return UpdateResult(
                timestamp=datetime.now(UTC).isoformat().replace("+00:00", "Z"),
                fqdn=self.fqdn,
                url=url,
                status_code=None,
                response_body="",
                success=False,
                error=str(e),
            )


def random_delay(min_seconds: int = 2, max_seconds: int = 7) -> int:
    """
    Sleep for a random delay between min and max seconds.

    Returns:
        The delay used (for observability).
    """
    delay = random.randint(min_seconds, max_seconds)
    time.sleep(delay)

    return delay


def parse_args() -> argparse.Namespace:
    """
    Parse CLI arguments.
    """
    parser = argparse.ArgumentParser(
        description="FreeDNS Afraid.org Dynamic DNS updater"
    )

    parser.add_argument(
        "--key",
        help="FreeDNS update key (or set FREEDNS_KEY env var)",
        default=os.getenv("FREEDNS_KEY"),
    )

    parser.add_argument(
        "--fqdn",
        help="Fully qualified domain name (metadata only)",
        default=os.getenv("FREEDNS_FQDN"),
    )

    parser.add_argument(
        "--timeout",
        type=int,
        default=15,
        help="HTTP timeout in seconds (default: 15)",
    )

    parser.add_argument(
        "--no-delay",
        action="store_true",
        help="Disable random startup delay",
    )

    return parser.parse_args()


def main() -> int:
    """
    Main execution entry point.
    """
    args = parse_args()

    if not args.key:
        print("ERROR: Missing FreeDNS key (use --key or FREEDNS_KEY env var)", file=sys.stderr)
        return 2

    if not args.no_delay:
        delay = random_delay(2, 7)

    updater = FreeDNSUpdater(
        key=args.key,
        fqdn=args.fqdn,
        timeout=args.timeout,
    )

    result = updater.update()

    print(json.dumps(asdict(result), indent=2))

    return 0 if result.success else 1


if __name__ == "__main__":
    raise SystemExit(main())

# end of script
