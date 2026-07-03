# afraid-org-dyn-dns-update

A production-ready Python 3.11+ client for updating Dynamic DNS records on **freedns.afraid.org**.

This project modernizes a simple shell-based updater by providing structured JSON output, improved error handling, and a clean, maintainable codebase suitable for production use and automation.

---

# Project Goals

This project emphasizes:

- Readability
- Maintainability
- Security
- Simplicity
- Modern Python practices
- Production readiness

The implementation follows Python "best practices":

- PEP 8
- PEP 20 (The Zen of Python)
- PEP 257
- Type hints throughout
- Context managers
- Robust exception handling
- Structured output suitable for automation

---

# Features

- Python 3.11+ compatible
- Zero third-party dependencies (uses only the Python standard libraries)
- Updates FreeDNS Dynamic DNS records using the official update endpoint
- Supports configuration via environment variables or command-line arguments
- Randomized startup delay (2–7 seconds) to avoid synchronized update bursts
- Captures:
  - HTTP status code
  - Response body
  - Success/failure status
  - Error information
  - Request timestamp (UTC, RFC 3339 / ISO 8601)
- Structured JSON output suitable for:
  - Log aggregation
  - SIEM ingestion
  - Automation
  - Monitoring
- Production-ready error handling

---

# Potential Future Enhancements

Potential future improvements include:

- Config file support (TOML/YAML/INI)
- Optional logging to file or syslog
- Retry/backoff support
- IPv4/IPv6 detection and reporting
- Response parsing and classification
- Prometheus metrics endpoint
- HTTP client migration to `httpx`
- Unit and integration test suite
- GitHub Actions CI pipeline

---

# Requirements

* Python 3.11+
* No external dependencies (standard library only)

---

Clone the repository.

```bash
git clone https://github.com/MurkySoup/afraid-org-dyn-dns-update.git
cd afraid-org-dyn-dns-update
```

Verify your Python version.

```bash
python3 --version
```

---

# Configuration

The updater supports both environment variables and command-line arguments.

## Environment Variables (Recommended)

| Variable | Description |
|----------|-------------|
| `FREEDNS_KEY` | FreeDNS update token |
| `FREEDNS_FQDN` | DNS name being updated (used for logging/metadata) |

Example:

```bash
export FREEDNS_KEY="[your-update-token]"
export FREEDNS_FQDN="[host.example.com]"
```

---

# Usage

## Basic (assumes use of pre-defined environment variables)

```bash
python3 freedns_updater.py
```

## Using command-line arguments

```bash
python3 freedns_updater.py \
    --key "your-update-token" \
    --fqdn "host.example.com"
```

## Disable the random startup delay

```bash
python3 freedns_updater.py --no-delay
```

## Specify a custom timeout

```bash
python3 freedns_updater.py --timeout 30
```

---

## Example Output

```json
{
  "timestamp": "2026-07-02T15:08:34.217381Z",
  "fqdn": "hist.example.com",
  "url": "https://freedns.afraid.org/dynamic/update.php?[redacted]",
  "status_code": 200,
  "response_body": "ERROR: Address 1.2.3.4 has not changed.\n",
  "success": true,
  "error": null
}
```

## Exit Codes

| Exit Code | Meaning |
|-----------|---------|
| 0 | Update completed successfully |
| 1 | Update request failed |
| 2 | Missing FreeDNS update token |

---

# Scheduling

The updater is suitable (and primarily intended) for execution from cron or systemd timers.

Example cron entry (every 15 minutes):

```cron
*/15 * * * * FREEDNS_KEY="your-token" FREEDNS_FQDN="host.example.com" \
/usr/bin/python3 /opt/freedns/freedns_updater.py >> /var/log/freedns-updater.log 2>&1
```

Since the updater introduces a random startup delay of 2–7 seconds by default, multiple systems running on the same schedule are less likely to contact the FreeDNS service simultaneously.

---

# Contributing

Contributions are welcome. When submitting pull requests, please:

- Maintain Python 3.11+ compatibility.
- Preserve zero third-party runtime dependencies unless there is a compelling justification.
- Include type hints and docstrings.
- Follow PEP 8 formatting.
- Keep the code modular and well-tested.

---

# Code Security Notes

- **Never commit your update token to source control.**
- Prefer environment variables over hardcoding credentials.
- Restrict permissions on any files containing secrets.
- All communications should occur over HTTPS (TLS v1.3 preferred).

---

# License

This tool is released under the Apache 2.0 license. See the LICENSE file in this repo for details.

---

# Built With

* [Python](https://www.python.org) designed by Guido van Rossum

---

# Author

Rick Pelletier
