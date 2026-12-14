"""Quote capture parsing and the generated evidence table."""
from pathlib import Path

import pytest

from scripts.capture_quote import parse_capture, parse_offers, parse_snippets, slugify
from scripts.procurement_report import build_row, load_dir, render

REPO = Path(__file__).resolve().parent.parent
HTML = """
<html><head><title>Widget 3D Printer | Store</title></head><body>
<script type="application/ld+json">
{"name": "Widget 3D Printer - Widget", "priceCurrency": "USD", "price": 299}
{"name": "Widget 3D Printer - Widget Combo", "price": 399, "priceCurrency": "USD"}
</script>
<p>Specification Build Volume(W*D*H) 220&times;220&times;250 mm&sup3;</p>
<p>Nozzle 0.4 mm</p>
</body></html>
"""


def test_parse_offers_extracts_variant_prices():
    offers = parse_offers(HTML)
    prices = sorted(o.price for o in offers)
    assert prices == [299.0, 399.0]
    assert {o.currency for o in offers} == {"USD"}


def test_parse_snippets_normalises_entities():
    snippets = parse_snippets(HTML)
    assert any("220x220x250" in s for s in snippets)


def test_capture_records_status_and_hash():
    capture = parse_capture("https://example.com/p", HTML, 200, "2026-01-01T00:00:00+00:00")
    assert capture.http_status == 200
    assert len(capture.sha256) == 64
    assert capture.title.startswith("Widget 3D Printer")
    assert capture.bytes == len(HTML.encode())


def test_slugify_is_filesystem_safe():
    assert slugify("https://shop.example.com/products/x1?y=1") == (
        "shop-example-com-products-x1-y-1"
    )


def test_build_row_picks_lowest_and_highest_variant():
    capture = parse_capture("https://example.com/p", HTML, 200, "2026-01-01T00:00:00+00:00")
    row = build_row(
        {
            "url": capture.url,
            "title": capture.title,
            "fetched_at": capture.fetched_at,
            "http_status": capture.http_status,
            "offers": [{"name": o.name, "price": o.price, "currency": o.currency} for o in capture.offers],
            "snippets": capture.snippets,
            "blocked_reason": "",
        }
    )
    assert (row["low"], row["high"], row["currency"]) == (299.0, 399.0, "USD")
    assert row["volume"] == "220 x 220 x 250 mm"


def test_blocked_capture_is_reported_not_hidden():
    markdown = render(
        [
            {
                "url": "https://blocked.example/x",
                "fetched_at": "2026-01-01T00:00:00+00:00",
                "http_status": 429,
                "offers": [],
                "snippets": [],
                "blocked_reason": "HTTP 429 Too Many Requests",
            }
        ]
    )
    assert "HTTP 429 Too Many Requests" in markdown
    assert "Unreachable during this capture session" in markdown


def test_committed_quote_table_matches_captures():
    """The published table must be regenerated whenever captures change."""
    committed = (REPO / "docs/phase-01/HARDWARE-QUOTES.md").read_text()
    assert committed == render(load_dir(REPO / "experiments/quotes"))


def test_captures_are_complete_records():
    for capture in load_dir(REPO / "experiments/quotes"):
        assert capture["url"].startswith("https://")
        assert capture["fetched_at"]
        if capture["http_status"] == 200:
            assert len(capture["sha256"]) == 64
            assert capture["bytes"] > 0
        else:
            assert capture["blocked_reason"], capture["url"]
