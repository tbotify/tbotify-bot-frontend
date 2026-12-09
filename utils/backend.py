from collections.abc import Iterable

from merchant import merchant_pb2, merchant_pb2_grpc
from payment import payment_pb2_grpc
from user import user_pb2, user_pb2_grpc
from payment import payment_pb2, payment_pb2_grpc

TIMEOUT = 5.0
ORDER_TIMEOUT = 10.0


class Backend:
    def __init__(
        self,
        merchants: merchant_pb2_grpc.MerchantServiceStub,
        users: user_pb2_grpc.UserServiceStub,
        payments: payment_pb2_grpc.PaymentServiceStub,
    ):
        self._merchants = merchants
        self._users = users
        self._payments = payments

    async def get_merchant_by_alias(self, alias: str) -> merchant_pb2.MerchantResponse:
        return await self._merchants.GetMerchant(
            merchant_pb2.GetMerchantRequest(alias=alias), timeout=TIMEOUT)

    async def get_merchant(self, merchant_id: int) -> merchant_pb2.MerchantResponse:
        return await self._merchants.GetMerchant(
            merchant_pb2.GetMerchantRequest(id=merchant_id), timeout=TIMEOUT)

    async def get_user(self, telegram_id: int) -> user_pb2.UserResponse:
        return await self._users.GetUser(
            user_pb2.GetUserRequest(telegram_id=str(telegram_id)), timeout=TIMEOUT)

    async def create_user(self, telegram_id: int) -> user_pb2.UserCreatedResponse:
        return await self._users.CreateUser(
            user_pb2.CreateUserRequest(telegram_id=str(telegram_id)), timeout=TIMEOUT)

    # ---------- каталог ----------
    async def list_categories(self, alias: str) -> list[merchant_pb2.Category]:
        resp = await self._merchants.ListCategories(
            merchant_pb2.ListCategoriesRequest(merchant=_ref(alias)), timeout=TIMEOUT)
        return list(resp.categories)

    async def list_products(
        self, alias: str, category_ids: Iterable[str] = (),
    ) -> list[merchant_pb2.Product]:
        resp = await self._merchants.ListProducts(
            merchant_pb2.ListProductsRequest(
                merchant=_ref(alias), category_ids=list(category_ids)),
            timeout=TIMEOUT)
        return list(resp.products)

    async def list_items(
        self, alias: str, product_ids: Iterable[str] = (),
    ) -> merchant_pb2.ListItemsResponse:
        """Ответ содержит items и pricing (id предмета -> цена)."""
        return await self._merchants.ListItems(
            merchant_pb2.ListItemsRequest(
                merchant=_ref(alias), product_ids=list(product_ids)),
            timeout=TIMEOUT)

    async def get_item(self, alias: str, item_id: str) -> merchant_pb2.GetItemResponse:
        """Один предмет по id. Ответ: item (с наследованием полей от продукта) и price."""
        return await self._merchants.GetItem(
            merchant_pb2.GetItemRequest(merchant=_ref(alias), item_id=item_id),
            timeout=TIMEOUT)

    async def create_order(
        self, alias: str, telegram_id: int, item_id: str,
        attributes: dict[str, str], idempotency_key: str,
    ) -> payment_pb2.Order:
        """Повтор с тем же idempotency_key возвращает уже созданный заказ."""
        return await self._payments.CreateOrder(
            payment_pb2.CreateOrderRequest(
                merchant=_ref(alias), telegram_id=telegram_id, item_id=item_id,
                attributes=attributes, idempotency_key=idempotency_key),
            timeout=ORDER_TIMEOUT)

    async def get_order(self, alias: str, telegram_id: int, order_id: int) -> payment_pb2.Order:
        return await self._payments.GetOrder(
            payment_pb2.GetOrderRequest(
                merchant=_ref(alias), telegram_id=telegram_id, order_id=order_id),
            timeout=TIMEOUT)

    async def cancel_order(self, alias: str, telegram_id: int, order_id: int) -> payment_pb2.Order:
        return await self._payments.CancelOrder(
            payment_pb2.CancelOrderRequest(
                merchant=_ref(alias), telegram_id=telegram_id, order_id=order_id),
            timeout=TIMEOUT)


def _ref(alias: str) -> merchant_pb2.MerchantRef:
    return merchant_pb2.MerchantRef(alias=alias)
