"""
keep_awake.py - pings a Render service so it never idles out.

Render free web services sleep after ~15 minutes without inbound traffic.

Modes:
    python keep_awake.py URL           loop forever, ping every PING_INTERVAL seconds
    python keep_awake.py --once URL    ping once (with retries) and exit; used by GitHub Actions

URL can also come from the PING_URL environment variable.
With no URL given, it pings DEFAULT_URL (the /health route).

Env vars:
    PING_URL        full URL to ping
    PING_INTERVAL   seconds between pings in loop mode (default 600, keep under 840)
    PING_TIMEOUT    request timeout in seconds (default 60; cold starts are slow)
"""

import os
import sys
import time
import urllib.request
import urllib.error
from datetime import datetime

DEFAULT_URL = "https://shasha-qi.onrender.com/health"
INTERVAL = int(os.getenv("PING_INTERVAL", "600"))
TIMEOUT = int(os.getenv("PING_TIMEOUT", "60"))


def log(msg: str) -> None:
    print(f"[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] {msg}", flush=True)


def ping(url: str) -> bool:
    req = urllib.request.Request(url, headers={"User-Agent": "keep-awake/1.0"})
    try:
        with urllib.request.urlopen(req, timeout=TIMEOUT) as res:
            res.read(1)  # don't download the whole body
            log(f"OK {res.status} {url}")
            return True
    except urllib.error.HTTPError as e:
        log(f"HTTP {e.code} (server is awake) {url}")
        return True
    except Exception as e:
        log(f"FAILED {url}: {e}")
        return False


def run_once(url: str) -> int:
    for attempt in range(1, 4):
        if ping(url):
            return 0
        log(f"Retry {attempt}/3 in 30s")
        time.sleep(30)
    return 1


def run_loop(url: str) -> None:
    log(f"Pinging {url} every {INTERVAL}s")
    fails = 0
    while True:
        if ping(url):
            fails = 0
            time.sleep(INTERVAL)
        else:
            fails += 1
            time.sleep(min(30 * fails, 120))


def main() -> None:
    args = [a for a in sys.argv[1:] if a != "--once"]
    once = "--once" in sys.argv[1:]
    url = args[0] if args else (os.getenv("PING_URL") or DEFAULT_URL)
    if not url or not url.startswith("http"):
        sys.exit("Give the full URL: python keep_awake.py https://your-app.onrender.com/")
    if once:
        sys.exit(run_once(url))
    run_loop(url)


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        log("Stopped")
