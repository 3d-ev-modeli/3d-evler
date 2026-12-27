"""Release contracts for portfolio manifests and duplicated customer ticker content."""
from __future__ import annotations

import html
import re
from typing import Iterable, Mapping

CANCELLED_INFO_DRUM_ROUTE = "test-068v-info-drum-pilot-20261227.html"


def _codes(items: Iterable[Mapping[str, object]]) -> list[str]:
    codes = [str(item.get("code", "")) for item in items]
    if any(not re.fullmatch(r"\d{3}[VD]", code) for code in codes):
        raise ValueError("active manifest contains an invalid portfolio code")
    if len(codes) != len(set(codes)):
        raise ValueError("active manifest contains duplicate portfolio codes")
    return codes


def verify_same_active_scope(base_items: Iterable[Mapping[str, object]],
                             current_items: Iterable[Mapping[str, object]]) -> None:
    """Normal data updates cannot silently add, remove, or swap active portfolios."""
    base_codes = set(_codes(base_items))
    current_codes = set(_codes(current_items))
    if base_codes != current_codes:
        added = sorted(current_codes - base_codes)
        removed = sorted(base_codes - current_codes)
        raise ValueError(
            "active portfolio scope changed; use the separately reviewed scope-change "
            f"release (added={added}, removed={removed})"
        )


def verify_price_record(code: str, amount: int, currency: str) -> None:
    """Validate current source-derived values without freezing a historical amount."""
    if not isinstance(amount, int) or amount <= 0:
        raise ValueError(f"{code}: price must be a positive integer")
    if currency not in {"TRY", "USD"}:
        raise ValueError(f"{code}: unsupported currency {currency!r}")
    if code == "080D" and currency != "USD":
        raise ValueError("080D currency must remain USD unless separately authorized")


def expected_ticker_lines(item: Mapping[str, object]) -> list[str]:
    lines: list[object] = [item.get("caption", ""), item.get("shareTitle", "")]
    lines.extend(str(item.get("shareDescription", "")).splitlines())
    return [str(line).strip() for line in lines if str(line).strip()]


def extract_ticker_groups(page_html: str) -> list[list[str]]:
    """Return each rendered HTML ticker group's text spans in document order."""
    groups = re.findall(
        r'<div\b[^>]*class=["\'][^"\']*\binfoTickerGroup\b[^"\']*["\'][^>]*>'
        r'([\s\S]*?)</div>',
        page_html,
        flags=re.IGNORECASE,
    )
    result: list[list[str]] = []
    for group in groups:
        raw_lines = re.findall(
            r'<span\b[^>]*class=["\'][^"\']*\binfoTickerText\b[^"\']*["\'][^>]*>'
            r'([\s\S]*?)</span>',
            group,
            flags=re.IGNORECASE,
        )
        result.append([html.unescape(re.sub(r"<[^>]+>", "", line)).strip()
                       for line in raw_lines])
    return result


def verify_ticker_groups(page_html: str, item: Mapping[str, object]) -> None:
    """Require both looping ticker copies to match current manifest detail lines exactly."""
    groups = extract_ticker_groups(page_html)
    expected = expected_ticker_lines(item)
    if len(groups) != 2:
        raise ValueError(f"{item.get('code')}: expected two duplicated ticker groups, found {len(groups)}")
    if not expected:
        raise ValueError(f"{item.get('code')}: current ticker source lines are empty")
    for index, actual in enumerate(groups, start=1):
        if actual != expected:
            first = next((n for n, (want, got) in enumerate(zip(expected, actual), start=1)
                          if want != got), min(len(expected), len(actual)) + 1)
            raise ValueError(
                f"{item.get('code')}: ticker group {index} differs from current manifest "
                f"at line {first} (expected {len(expected)} lines, found {len(actual)})"
            )


def verify_cancelled_pilot_isolated(share_path: str, page_html: str) -> None:
    """A cancelled test route must never become an active customer route or link."""
    if share_path.replace("\\", "/").endswith(CANCELLED_INFO_DRUM_ROUTE):
        raise ValueError("cancelled 068V information-drum pilot is listed as an active share route")
    if CANCELLED_INFO_DRUM_ROUTE in page_html:
        raise ValueError("cancelled 068V information-drum pilot is referenced by a customer page")
