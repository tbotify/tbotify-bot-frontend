from cache.shop import Shop
from core.emoji import Emoji
from core.screen import *

import grpc

from core.screen import *
from core.emoji import *
from core.text import *


class MainScreen(Screen):
    name = "main"

    def __init__(self, shop: Shop):
        self.shop = shop

    async def render(self, ctx: Ctx) -> View:
        try:
            resp = await self.shop.get()
        except grpc.aio.AioRpcError:
            resp = None

        merchant = resp.config.merchant if resp else None
        photo = (resp.config.banners.get("main") or None) if resp else None

        return View(
            self._text(merchant),
            kb(
                [btn(f"{Emoji.CART} Каталог", "categories")],
                [btn(f"{Emoji.USER} Профиль", "profile")],
            ),
            photo=photo,
        )

    @staticmethod
    def _text(m) -> str:
        hello = f"{Emoji.WAVE} Добро пожаловать"
        parts = [bold(f"{hello} в {esc(m.title)}!") if m and m.title else bold(f"{hello}!")]

        if m and m.description:
            parts.append(esc(m.description))

        links = []
        if m and m.public_channel_url:
            links.append(bold(link(f"{Emoji.LOUDSPEAKER} Переходи в наш канал", m.public_channel_url)))
        if m and m.review_channel_url:
            links.append(bold(link(f"{Emoji.MAIL} Канал с отзывами", m.review_channel_url)))
        if links:
            parts.append("\n".join(links))

        parts.append(f"Выберите раздел ниже {Emoji.POINT_DOWN}")
        return "\n\n".join(parts)


class ProfileScreen(Screen):
    name = "profile"

    async def render(self, ctx: Ctx) -> View:
        return View("Ваш профиль", kb([btn("Назад", "main")]))