# -*- coding: utf-8 -*-
"""Tests du prix Nano (XNO) dans l'affichage MAX7219."""

import sys
import types
import unittest
from decimal import Decimal

if "requests" not in sys.modules:
    requests = types.ModuleType("requests")
    requests.RequestException = type("RequestException", (Exception,), {})
    requests.Session = object
    sys.modules["requests"] = requests

if "luma" not in sys.modules:
    serial = types.ModuleType("luma.core.interface.serial")
    serial.noop = lambda: None
    serial.spi = lambda **kwargs: None
    legacy = types.ModuleType("luma.core.legacy")
    legacy.show_message = lambda *args, **kwargs: None
    font = types.ModuleType("luma.core.legacy.font")
    font.LCD_FONT = None
    font.proportional = lambda f: f
    device = types.ModuleType("luma.led_matrix.device")
    device.max7219 = object
    for name, mod in (
        ("luma", types.ModuleType("luma")),
        ("luma.core", types.ModuleType("luma.core")),
        ("luma.core.interface", types.ModuleType("luma.core.interface")),
        ("luma.core.interface.serial", serial),
        ("luma.core.legacy", legacy),
        ("luma.core.legacy.font", font),
        ("luma.led_matrix", types.ModuleType("luma.led_matrix")),
        ("luma.led_matrix.device", device),
    ):
        sys.modules[name] = mod

sys.path.insert(0, __file__.rsplit("/", 1)[0])
import btc_max7219  # noqa: E402


class FakeResponse:
    def __init__(self, payload):
        self._payload = payload

    def raise_for_status(self):
        return None

    def json(self):
        return self._payload


class FakeSession:
    def __init__(self, payload):
        self._payload = payload
        self.url = None

    def get(self, url, timeout=None):
        self.url = url
        return FakeResponse(self._payload)


class TestXnoPrice(unittest.TestCase):
    def test_coingecko_url_requests_nano(self):
        self.assertIn("ids=bitcoin,ethereum,nano", btc_max7219.Settings().coingecko_url)

    def test_fetch_price_maps_nano_to_xno(self):
        settings = btc_max7219.Settings()
        session = FakeSession(
            {"bitcoin": {"usd": 90000}, "ethereum": {"usd": 3000}, "nano": {"usd": 0.4512}}
        )
        prices = btc_max7219.fetch_prices_usd(session, settings)
        self.assertEqual(session.url, settings.coingecko_url)
        self.assertEqual(prices["XNO"], Decimal("0.4512"))
        self.assertEqual(prices["BTC"], Decimal("90000"))

    def test_fetch_price_error_returns_none(self):
        prices = btc_max7219.fetch_prices_usd(FakeSession({}), btc_max7219.Settings())
        self.assertEqual(prices, {"BTC": None, "ETH": None, "XNO": None})

    def test_format_price_keeps_small_xno_price_visible(self):
        self.assertEqual(btc_max7219.format_price(Decimal("0.4512")), "0.4512")
        self.assertEqual(btc_max7219.format_price(Decimal("90000")), "90,000")


if __name__ == "__main__":
    unittest.main()
