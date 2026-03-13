import hashlib
import hmac
import logging
import time
import requests
from urllib.parse import urlencode

logger = logging.getLogger("trading_bot.client")
BASE_URL = "https://testnet.binancefuture.com"


class BinanceAPIError(Exception):
    def __init__(self, code, message):
        self.code = code
        self.message = message
        super().__init__(f"Binance API Error {code}: {message}")


class BinanceClient:
    def __init__(self, api_key, api_secret, base_url=BASE_URL):
        self._api_key = api_key
        self._api_secret = api_secret
        self._base_url = base_url.rstrip("/")
        self._session = requests.Session()
        self._session.headers.update({"X-MBX-APIKEY": self._api_key})
        logger.debug("BinanceClient initialised")

    def _timestamp(self):
        return int(time.time() * 1000)

    def _sign(self, params):
        qs = urlencode(params)
        sig = hmac.new(self._api_secret.encode(), qs.encode(), hashlib.sha256).hexdigest()
        params["signature"] = sig
        return params

    def _request(self, method, endpoint, params=None, signed=False):
        params = params or {}
        if signed:
            params["timestamp"] = self._timestamp()
            params["recvWindow"] = 60000
            params = self._sign(params)
        url = f"{self._base_url}{endpoint}"
        logger.debug("-> %s %s", method, url)
        try:
            if method == "GET":
                r = self._session.get(url, params=params, timeout=10)
            elif method == "POST":
                r = self._session.post(url, data=params, timeout=10)
            elif method == "DELETE":
                r = self._session.delete(url, params=params, timeout=10)
        except requests.exceptions.RequestException as e:
            logger.error("Network error: %s", e)
            raise
        data = r.json()
        if isinstance(data, dict) and data.get("code", 0) < 0:
            raise BinanceAPIError(data["code"], data.get("msg", "Unknown"))
        if not r.ok:
            raise BinanceAPIError(r.status_code, r.text)
        return data

    def place_order(self, **kwargs):
        logger.info("Placing order: %s", kwargs)
        r = self._request("POST", "/fapi/v1/order", params=kwargs, signed=True)
        logger.info("Order placed: orderId=%s status=%s", r.get("orderId"), r.get("status"))
        return r

    def get_account(self):
        return self._request("GET", "/fapi/v2/account", signed=True)

    def get_open_orders(self, symbol=None):
        params = {"symbol": symbol} if symbol else {}
        return self._request("GET", "/fapi/v1/openOrders", params=params, signed=True)

    def cancel_order(self, symbol, order_id):
        return self._request("DELETE", "/fapi/v1/order", params={"symbol": symbol, "orderId": order_id}, signed=True)
