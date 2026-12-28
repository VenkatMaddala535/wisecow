#!/usr/bin/env python3
"""Report whether an application is UP or DOWN from its HTTP status code."""
import argparse
import http.client
import ssl
import sys
import time
import urllib.error
import urllib.request


def check(url, timeout, context):
    """Return (is_up, detail) for one request."""
    start = time.time()
    try:
        with urllib.request.urlopen(url, timeout=timeout, context=context) as r:
            code = r.status
    except urllib.error.HTTPError as e:  # 4xx and 5xx responses
        return False, f"HTTP {e.code}"
    except (OSError, http.client.HTTPException) as e:  # refused, timeout, DNS, TLS
        return False, f"no response ({getattr(e, 'reason', None) or e})"
    return 200 <= code < 400, f"HTTP {code} in {(time.time() - start) * 1000:.0f} ms"


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("url", help="for example http://localhost:4499")
    p.add_argument("--timeout", type=float, default=5, help="seconds per try")
    p.add_argument("--retries", type=int, default=3, help="tries before DOWN")
    p.add_argument("--insecure", action="store_true", help="accept self-signed certificates")
    args = p.parse_args()
    if not args.url.startswith(("http://", "https://")):
        p.error("url must start with http:// or https://")

    context = ssl._create_unverified_context() if args.insecure else None
    tries = max(1, args.retries)
    for attempt in range(1, tries + 1):
        up, detail = check(args.url, args.timeout, context)
        if up:
            break
        if attempt < tries:
            time.sleep(1)

    print(f"{time.strftime('%Y-%m-%d %H:%M:%S')} {'UP' if up else 'DOWN'} {args.url} - {detail}")
    return 0 if up else 1


if __name__ == "__main__":
    sys.exit(main())
