import asyncio
import time

from merchant.merchant_pb2 import Product
from utils.backend import Backend


class Shop:
    def __init__(self, backend: Backend, alias: str, ttl: float = 60.0):
        self._backend = backend
        self._alias = alias
        self._ttl = ttl
        self._value = None
        self._expires = 0.0
        self._lock = asyncio.Lock()

    async def get(self):
        if self._value is not None and time.monotonic() < self._expires:
            return self._value

        async with self._lock:
            if self._value is None or time.monotonic() >= self._expires:
                try:
                    self._value = await self._backend.get_merchant_by_alias(self._alias)
                    self._expires = time.monotonic() + self._ttl
                except Exception:
                    if self._value is None:
                        raise

            return self._value

    async def banner(self, key: str) -> str | None:
        return (await self.get()).config.banners.get(key) or None