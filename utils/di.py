from collections.abc import AsyncIterator
from typing import NewType

import grpc
from aiogram import Bot
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode
from aiogram.fsm.storage.redis import RedisStorage
from dishka import Provider, Scope, provide

from payment import payment_pb2_grpc
from utils.backend import Backend
from utils.settings import Settings
from cache.shop import Shop
from core.screen import Navigator
from merchant import merchant_pb2_grpc
from screens.items import CategoriesScreen, ItemsScreen, ProductsScreen, ItemScreen
from screens.order import AttributeScreen, CancelScreen, OrderStatusScreen, PaymentScreen, PayScreen
from screens.menu import *
from utils.catalog import Catalog
from events.order_events import OrderEventsListener
from redis.asyncio import Redis
from user import user_pb2_grpc

MerchantChannel = NewType("MerchantChannel", grpc.aio.Channel)
UserChannel = NewType("UserChannel", grpc.aio.Channel)
PaymentChannel = NewType("PaymentChannel", grpc.aio.Channel)


def _read(path: str) -> bytes:
    with open(path, "rb") as f:
        return f.read()


class AppProvider(Provider):
    scope = Scope.APP

    @provide
    def settings(self) -> Settings:
        return Settings.from_env()

    @provide
    def credentials(self, s: Settings) -> grpc.ChannelCredentials:
        return grpc.ssl_channel_credentials(
            root_certificates=_read(s.tls_ca),
            private_key=_read(s.tls_key),
            certificate_chain=_read(s.tls_cert),
        )

    @provide
    async def merchant_channel(
        self, s: Settings, creds: grpc.ChannelCredentials
    ) -> AsyncIterator[MerchantChannel]:
        channel = grpc.aio.secure_channel(s.merchant_grpc_addr, creds)
        yield MerchantChannel(channel)
        await channel.close()

    @provide
    async def user_channel(
        self, s: Settings, creds: grpc.ChannelCredentials
    ) -> AsyncIterator[UserChannel]:
        channel = grpc.aio.secure_channel(s.user_grpc_addr, creds)
        yield UserChannel(channel)
        await channel.close()

    @provide
    async def payment_channel(
        self, s: Settings, creds: grpc.ChannelCredentials
    ) -> AsyncIterator[PaymentChannel]:
        channel = grpc.aio.secure_channel(s.payment_grpc_addr, creds)
        yield PaymentChannel(channel)
        await channel.close()

    @provide
    def merchant_stub(self, ch: MerchantChannel) -> merchant_pb2_grpc.MerchantServiceStub:
        return merchant_pb2_grpc.MerchantServiceStub(ch)

    @provide
    def user_stub(self, ch: UserChannel) -> user_pb2_grpc.UserServiceStub:
        return user_pb2_grpc.UserServiceStub(ch)

    @provide
    def payment_stub(self, ch: PaymentChannel) -> payment_pb2_grpc.PaymentServiceStub:
        return payment_pb2_grpc.PaymentServiceStub(ch)

    backend = provide(Backend)

    @provide
    async def bot(self, s: Settings) -> AsyncIterator[Bot]:
        bot = Bot(
            token=s.bot_token,
            default=DefaultBotProperties(parse_mode=ParseMode.HTML),
        )
        yield bot
        await bot.session.close()

    @provide
    async def storage(self, s: Settings) -> AsyncIterator[RedisStorage]:
        storage = RedisStorage.from_url(s.redis_url, state_ttl=900, data_ttl=900)
        yield storage
        await storage.close()

    @provide
    async def redis(self, s: Settings) -> AsyncIterator[Redis]:
        client = Redis.from_url(s.redis_url, decode_responses=True)
        yield client
        await client.aclose()

    order_events = provide(OrderEventsListener)

    @provide
    def shop(self, backend: Backend, s: Settings) -> Shop:
        return Shop(backend, s.merchant_alias)

    @provide
    def catalog(self, backend: Backend, s: Settings) -> Catalog:
        return Catalog(backend, s.merchant_alias)

    @provide
    def navigator(self, shop: Shop, catalog: Catalog, backend: Backend, s: Settings) -> Navigator:
        alias = s.merchant_alias
        nav = Navigator()
        nav.register(
            MainScreen(shop),
            ProfileScreen(),
            CategoriesScreen(catalog, shop),
            ProductsScreen(catalog),
            ItemsScreen(catalog),
            ItemScreen(catalog, shop),
            PaymentScreen(catalog, backend, alias),
            AttributeScreen(catalog, backend, alias),
            PayScreen(catalog, backend, alias),
            OrderStatusScreen(catalog, backend, alias),
            CancelScreen(catalog, backend, alias),
        )
        return nav