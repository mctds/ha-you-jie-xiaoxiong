"""HTTP client for Xiaoxiong oil prices."""

from __future__ import annotations

import aiohttp

from .const import SOURCE_URL
from .parser import OilPriceData, parse_oil_price_html


class YouJieApiError(RuntimeError):
    """Raised when the source cannot be fetched."""


class YouJieClient:
    """Fetch and parse the national oil price page."""

    def __init__(self, session: aiohttp.ClientSession) -> None:
        self._session = session

    async def async_get_prices(self, province: str) -> OilPriceData:
        try:
            timeout = aiohttp.ClientTimeout(total=20)
            async with self._session.get(
                SOURCE_URL,
                timeout=timeout,
                headers={
                    "Accept": "text/html,application/xhtml+xml",
                    "User-Agent": "HomeAssistant-YouJie/1.0",
                },
            ) as response:
                response.raise_for_status()
                payload = await response.read()
                charset = response.charset
        except (aiohttp.ClientError, TimeoutError) as err:
            raise YouJieApiError(f"获取小熊油耗油价失败：{err}") from err

        for encoding in (charset, "utf-8", "gb18030"):
            if not encoding:
                continue
            try:
                html = payload.decode(encoding)
                break
            except (LookupError, UnicodeDecodeError):
                continue
        else:
            raise YouJieApiError("源站页面编码无法识别")

        return parse_oil_price_html(html, province)
