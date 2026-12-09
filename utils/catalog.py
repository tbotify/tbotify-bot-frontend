from collections.abc import Iterable

from merchant import merchant_pb2
from utils.backend import Backend


class Catalog:
    """Каталог текущего магазина: alias зашит в экземпляр, кэша нет."""

    def __init__(self, backend: Backend, alias: str):
        self._backend = backend
        self._alias = alias

    async def categories(self) -> list[merchant_pb2.Category]:
        return await self._backend.list_categories(self._alias)

    async def products(self, *category_ids: str) -> list[merchant_pb2.Product]:
        return await self._backend.list_products(self._alias, category_ids)

    async def items(self, *product_ids: str) -> merchant_pb2.ListItemsResponse:
        return await self._backend.list_items(self._alias, product_ids)

    async def item(self, item_id: str) -> merchant_pb2.GetItemResponse:
        return await self._backend.get_item(self._alias, item_id)
