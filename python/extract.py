"""Download one filing history per issuer. Run from the repository root."""
import json
import os
import time
from pathlib import Path

import requests

ISSUERS = dict(DAL=27904, UAL=100517, AAL=6201, LUV=92380, JBLU=1158463, ALK=766421)
RAW = Path("data/raw")


def fetch(url, path):
    if path.exists():
        return json.loads(path.read_bytes())
    agent = os.environ["SEC_USER_AGENT"]
    if "@" not in agent:
        raise ValueError("Declare organization and contact email in SEC_USER_AGENT")
    for attempt in range(4):
        time.sleep(0.55)
        try:
            response = requests.get(url, timeout=(10, 90), headers={
                "User-Agent": agent, "Accept-Encoding": "gzip, deflate"})
            if response.status_code == 429 or response.status_code >= 500:
                time.sleep(max(2 ** (attempt + 1), int(response.headers.get("Retry-After", 0))))
                continue
            response.raise_for_status()
            obj = response.json()
            tmp = path.with_suffix(".part")
            tmp.write_bytes(response.content)
            tmp.replace(path)
            return obj
        except (requests.ConnectionError, requests.Timeout):
            if attempt == 3:
                raise
            time.sleep(2 ** attempt)
    raise RuntimeError(f"SEC unavailable: {url}")


def extract():
    RAW.mkdir(parents=True, exist_ok=True)
    for symbol, cik in ISSUERS.items():
        obj = fetch(f"https://data.sec.gov/api/xbrl/companyfacts/CIK{cik:010}.json",
                    RAW / f"{symbol}.json")
        if int(obj["cik"]) != cik:
            raise ValueError(symbol)
        print(symbol, obj["entityName"])


if __name__ == "__main__":
    extract()
