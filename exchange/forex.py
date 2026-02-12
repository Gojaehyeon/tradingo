import logging
import time
import urllib.request
import json

logger = logging.getLogger("tradingo.forex")

_cache: dict = {"rate": None, "timestamp": 0.0}
CACHE_TTL = 300  # 5 minutes


def get_usd_krw_rate() -> float:
    now = time.time()
    if _cache["rate"] and (now - _cache["timestamp"]) < CACHE_TTL:
        return _cache["rate"]

    try:
        url = "https://quotation-api-cdn.dunamu.com/v1/forex/recent?codes=FRX.KRWUSD"
        req = urllib.request.Request(url)
        req.add_header("User-Agent", "Mozilla/5.0")
        with urllib.request.urlopen(req, timeout=10) as resp:
            data = json.loads(resp.read().decode())
            rate = float(data[0]["basePrice"])
            _cache["rate"] = rate
            _cache["timestamp"] = now
            logger.debug(f"USD/KRW rate: {rate}")
            return rate
    except Exception as e:
        logger.error(f"Failed to fetch USD/KRW rate: {e}")
        return _cache["rate"] if _cache["rate"] else 1350.0
