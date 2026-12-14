"""Capture dated, auditable evidence from a public product page.

Why this exists: the research ledger must never contain a price or a
specification that nobody can reproduce. Each capture records the URL, the UTC
timestamp, the HTTP status, the SHA-256 of the response body, the page title,
the machine-readable offers found in schema.org JSON-LD, and short quoted
snippets around build-volume text.

What it deliberately does not do: store full page copies (size, copyright),
bypass a bot wall, follow a login, or interpret a price as "the" price. A
listing is one observation at one moment.

Usage:
    uv run python -m scripts.capture_quote URL [URL ...] --out experiments/quotes
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import urllib.error
import urllib.request
from dataclasses import asdict, dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from typing import Sequence

USER_AGENT = (
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
    "AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.4 Safari/605.1.15"
)
TIMEOUT_S = 30
MAX_SNIPPETS = 4
SNIPPET_CHARS = 220
VOLUME_PATTERNS = (
    r"\d{3}\s*[*×x]\s*\d{3}\s*[*×x]\s*\d{3}",
    r"build\s+volume[^<]{0,60}",
    r"print\s+volume[^<]{0,60}",
)
SPEC_WORDS = ("build volume", "print volume", "nozzle", "max speed", "bed")


@dataclass(frozen=True)
class Offer:
    name: str
    price: float
    currency: str


@dataclass(frozen=True)
class Capture:
    url: str
    fetched_at: str
    http_status: int
    sha256: str
    bytes: int
    title: str
    offers: list[Offer] = field(default_factory=list)
    snippets: list[str] = field(default_factory=list)
    blocked_reason: str = ""


def _text(html: str) -> str:
    html = re.sub(r"<script[^>]*>.*?</script>", " ", html, flags=re.S | re.I)
    html = re.sub(r"<style[^>]*>.*?</style>", " ", html, flags=re.S | re.I)
    text = re.sub(r"<[^>]+>", " ", html)
    for entity, char in (
        ("&nbsp;", " "),
        ("&times;", "x"),
        ("&#215;", "x"),
        ("&sup3;", "3"),
        ("&ndash;", " "),
        ("&mdash;", " "),
        ("&mu;", "u"),
        ("&deg;", " deg "),
        ("&amp;", "&"),
        ("&quot;", '"'),
        ("&#39;", "'"),
    ):
        text = text.replace(entity, char)
    return re.sub(r"\s+", " ", text).strip()


def parse_title(html: str) -> str:
    match = re.search(r"<title[^>]*>(.*?)</title>", html, flags=re.S | re.I)
    return re.sub(r"\s+", " ", match.group(1)).strip() if match else ""


def parse_offers(html: str) -> list[Offer]:
    """Extract schema.org offers; keeps only the first price per variant name."""
    offers: list[Offer] = []
    seen: set[tuple[str, float]] = set()
    # JSON-LD blocks may hold "name": "..." shortly before "price": N
    for match in re.finditer(r'"price"\s*:\s*"?([0-9]+\.?[0-9]*)"?', html):
        price = float(match.group(1))
        head = html[max(0, match.start() - 400) : match.start()]
        names = re.findall(r'"name"\s*:\s*"([^"]{2,90})"', head)
        window = html[max(0, match.start() - 600) : match.end() + 600]
        currency_match = re.search(r'"priceCurrency"\s*:\s*"([A-Z]{3})"', window)
        currency = currency_match.group(1) if currency_match else ""
        name = names[-1] if names else ""
        key = (name, price)
        if key in seen:
            continue
        seen.add(key)
        offers.append(Offer(name=name, price=price, currency=currency))
    return offers


def parse_snippets(html: str) -> list[str]:
    text = _text(html)
    snippets: list[str] = []
    lowered = text.lower()
    for pattern in VOLUME_PATTERNS:
        for match in re.finditer(pattern, lowered):
            snippet = text[max(0, match.start() - 40) : match.start() + SNIPPET_CHARS]
            snippet = snippet.strip()
            if snippet and snippet not in snippets:
                snippets.append(snippet)
            if len(snippets) >= MAX_SNIPPETS:
                return snippets
    return snippets


def parse_capture(url: str, body: str, status: int, fetched_at: str | None = None) -> Capture:
    data = body.encode("utf-8", errors="replace")
    return Capture(
        url=url,
        fetched_at=fetched_at or datetime.now(timezone.utc).isoformat(timespec="seconds"),
        http_status=status,
        sha256=hashlib.sha256(data).hexdigest(),
        bytes=len(data),
        title=parse_title(body),
        offers=parse_offers(body),
        snippets=parse_snippets(body),
    )


def fetch_capture(url: str, timeout: int = TIMEOUT_S) -> Capture:
    if not url.startswith("https://"):
        raise ValueError("only https URLs are captured")
    request = urllib.request.Request(url, headers={"User-Agent": USER_AGENT, "Accept-Language": "en"})
    fetched_at = datetime.now(timezone.utc).isoformat(timespec="seconds")
    try:
        with urllib.request.urlopen(request, timeout=timeout) as response:
            body = response.read().decode("utf-8", errors="replace")
            return parse_capture(url, body, response.status, fetched_at)
    except urllib.error.HTTPError as exc:
        return Capture(
            url=url,
            fetched_at=fetched_at,
            http_status=exc.code,
            sha256="",
            bytes=0,
            title="",
            blocked_reason=f"HTTP {exc.code} {exc.reason}",
        )
    except (urllib.error.URLError, TimeoutError, OSError) as exc:
        return Capture(
            url=url,
            fetched_at=fetched_at,
            http_status=0,
            sha256="",
            bytes=0,
            title="",
            blocked_reason=f"{type(exc).__name__}: {exc}",
        )


def slugify(url: str) -> str:
    slug = re.sub(r"^https?://", "", url)
    slug = re.sub(r"[^A-Za-z0-9]+", "-", slug).strip("-").lower()
    return slug[:90]


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Capture dated public page evidence")
    parser.add_argument("urls", nargs="+")
    parser.add_argument("--out", type=Path, default=Path("experiments/quotes"))
    args = parser.parse_args(argv)
    args.out.mkdir(parents=True, exist_ok=True)
    for url in args.urls:
        capture = fetch_capture(url)
        path = args.out / f"{slugify(url)}.json"
        path.write_text(json.dumps(asdict(capture), indent=2, ensure_ascii=False) + "\n")
        state = capture.blocked_reason or f"{len(capture.offers)} offers"
        print(f"{capture.http_status:>3} {state:<40} {url}")
    return 0


if __name__ == "__main__":  # pragma: no cover
    raise SystemExit(main())
