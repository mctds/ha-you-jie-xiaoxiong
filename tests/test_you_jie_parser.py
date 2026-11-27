from pathlib import Path
import importlib.util
import sys

import pytest


PARSER_PATH = Path(__file__).parents[1] / "custom_components" / "you_jie" / "parser.py"
SPEC = importlib.util.spec_from_file_location("you_jie_parser", PARSER_PATH)
parser = importlib.util.module_from_spec(SPEC)
assert SPEC.loader is not None
sys.modules[SPEC.name] = parser
SPEC.loader.exec_module(parser)


def test_parse_selected_province() -> None:
    html = (Path(__file__).parent / "fixtures" / "xiaoxiong_prices.html").read_text(
        encoding="utf-8"
    )
    data = parser.parse_oil_price_html(html, "四川省")
    assert data.prices == {"92": 8.11, "95": 8.67, "0": 7.73}
    assert data.source_date == "2026-11-27"
    assert data.previous_adjustment == "11-27"
    assert data.next_adjustment == "12-11"


def test_unknown_province_is_rejected() -> None:
    html = (Path(__file__).parent / "fixtures" / "xiaoxiong_prices.html").read_text(
        encoding="utf-8"
    )
    with pytest.raises(parser.OilPriceParseError):
        parser.parse_oil_price_html(html, "不存在省")
