"""Looks for every phone number of the contact list on the official page it came from. No model, no calls, no messages.

A number that was right in one year can be wrong in the next, and a wrong number can cost a worker the only call they get. Run this
before each release and once a month:

    python scripts/check_contact_numbers.py

It prints one line for each number: SEEN (the digits stand on the page), NOT SEEN (look by hand) or NO PAGE (the site does not
answer to programs). Exit code 1 when a page loaded and a number was not on it.
"""
from __future__ import annotations

import html
import json
import re
import subprocess
import sys
import unicodedata
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from urllib.request import Request, urlopen

LIST = Path(__file__).resolve().parents[1] / "packages/duecare-llm-chat/src/duecare/chat/harness/_contacts.json"


def page(url: str) -> str:
    try:
        with urlopen(Request(url, headers={"User-Agent": "Mozilla/5.0 (contact list check)"}), timeout=25) as answer:
            raw = answer.read()
        if raw[:4] == b"%PDF":  # needs the program pdftotext, otherwise it counts as a page that did not load
            raw = subprocess.run(["pdftotext", "-layout", "-", "-"], input=raw, capture_output=True, timeout=30, check=False).stdout
            return raw.decode("utf-8", "replace") + " " * 6000
        text = raw.decode("utf-8", "replace")
    except Exception:  # noqa: BLE001  a site that does not answer is a result here
        return ""
    text = "".join(str(unicodedata.digit(c)) if c.isdigit() and not c.isascii() else c for c in text)  # Nepali and Arabic digits
    return html.unescape(re.sub(r"(?s)<[^>]+>", " ", text)) + text


def on_page(number: str, text: str) -> bool:
    """Compares digits only. Long numbers need the last seven digits, short ones must stand alone."""
    digits = re.sub(r"\D", "", number.split("(")[0])
    if len(digits) >= 7:
        return digits[-7:] in re.sub(r"\D", "", text)
    return re.search(rf"(?<!\d){digits}(?!\d)", text) is not None


def sources(entry: dict) -> list[str]:
    where = entry.get("verified_source") or []
    return [where] if isinstance(where, str) else where


def main() -> int:
    entries = json.loads(LIST.read_text(encoding="utf-8"))["entries"]
    urls = sorted({u for e in entries for u in sources(e)})
    with ThreadPoolExecutor(12) as pool:
        pages = dict(zip(urls, pool.map(page, urls)))
    missing = 0
    for entry in entries:
        for field in ("phone", "phone_alt", "after_hours_alternative"):
            value = entry.get(field)
            if not value or not re.search(r"\d", value):
                continue
            texts = [pages.get(u, "") for u in sources(entry)]
            seen = any(on_page(value, t) for t in texts if t)
            short = any(len(t) < 6000 for t in texts) or not texts  # an empty shell or a block page
            missing += not seen and not short
            print(f"{'SEEN    ' if seen else 'NO PAGE ' if short else 'NOT SEEN'} {entry['name'][:52]:52s} {value}")
    return 1 if missing else 0


if __name__ == "__main__":
    sys.exit(main())
