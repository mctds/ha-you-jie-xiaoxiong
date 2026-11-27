"""HTML parser for Xiaoxiong national oil price data."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date, datetime
from html.parser import HTMLParser
import re


class OilPriceParseError(ValueError):
    """Raised when the source page cannot be parsed safely."""


@dataclass(frozen=True, slots=True)
class OilPriceData:
    """Parsed oil price snapshot."""

    province: str
    prices: dict[str, float]
    source_date: str | None
    previous_adjustment: str | None
    next_adjustment: str | None

    @property
    def source_stale(self) -> bool:
        """Return whether the announced next adjustment is overdue by two days."""
        if not self.next_adjustment:
            return False
        try:
            month, day = (int(part) for part in self.next_adjustment.split("-", 1))
            today = date.today()
            year = today.year
            candidate = date(year, month, day)
            if candidate < today and today.month == 1 and month == 12:
                candidate = date(year - 1, month, day)
            return (today - candidate).days > 1
        except (TypeError, ValueError):
            return False


class _TableParser(HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.rows: list[list[str]] = []
        self.text_parts: list[str] = []
        self._row: list[str] | None = None
        self._cell: list[str] | None = None

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        del attrs
        if tag == "tr":
            self._row = []
        elif tag in ("td", "th") and self._row is not None:
            self._cell = []

    def handle_data(self, data: str) -> None:
        cleaned = " ".join(data.split())
        if not cleaned:
            return
        self.text_parts.append(cleaned)
        if self._cell is not None:
            self._cell.append(cleaned)

    def handle_endtag(self, tag: str) -> None:
        if tag in ("td", "th") and self._row is not None and self._cell is not None:
            self._row.append(" ".join(self._cell).strip())
            self._cell = None
        elif tag == "tr" and self._row is not None:
            if self._row:
                self.rows.append(self._row)
            self._row = None
            self._cell = None


def _normalise(value: str) -> str:
    return re.sub(r"\s+", "", value).replace("＃", "#")


def _price(value: str) -> float | None:
    match = re.search(r"\d+(?:\.\d+)?", value)
    return float(match.group(0)) if match else None


def parse_oil_price_html(html: str, province: str) -> OilPriceData:
    """Parse a selected province from the national price table."""
    parser = _TableParser()
    parser.feed(html)

    header_map: dict[str, int] | None = None
    selected: dict[str, float] | None = None
    wanted = _normalise(province)

    for row in parser.rows:
        compact = [_normalise(cell) for cell in row]
        if any("92#" in cell for cell in compact) and any("95#" in cell for cell in compact):
            candidate: dict[str, int] = {}
            for index, cell in enumerate(compact):
                if "92#" in cell:
                    candidate["92"] = index
                elif "95#" in cell:
                    candidate["95"] = index
                elif cell.startswith("0#"):
                    candidate["0"] = index
            if all(key in candidate for key in ("92", "95", "0")):
                header_map = candidate
            continue

        if not row or compact[0] != wanted or header_map is None:
            continue

        prices: dict[str, float] = {}
        for key, index in header_map.items():
            if index >= len(row):
                raise OilPriceParseError(f"{province} 的 {key}# 列缺失")
            parsed = _price(row[index])
            if parsed is None:
                raise OilPriceParseError(f"{province} 的 {key}# 价格不可用")
            prices[key] = parsed
        selected = prices
        break

    if selected is None:
        raise OilPriceParseError(f"未在源站找到地区：{province}")

    page_text = " ".join(parser.text_parts)
    date_match = re.search(r"今日油价\s*[（(](\d{4}-\d{1,2}-\d{1,2})[）)]", page_text)
    if date_match:
        source_date = date_match.group(1)
    else:
        chinese_date = re.search(r"(\d{4})年(\d{1,2})月(\d{1,2})日", page_text)
        source_date = (
            datetime(
                int(chinese_date.group(1)),
                int(chinese_date.group(2)),
                int(chinese_date.group(3)),
            ).date().isoformat()
            if chinese_date
            else None
        )

    adjustment = re.search(
        r"上次调价[：:]\s*(\d{1,2}-\d{1,2}).*?下次调价[：:]\s*(\d{1,2}-\d{1,2})",
        page_text,
    )

    return OilPriceData(
        province=province,
        prices=selected,
        source_date=source_date,
        previous_adjustment=adjustment.group(1) if adjustment else None,
        next_adjustment=adjustment.group(2) if adjustment else None,
    )
