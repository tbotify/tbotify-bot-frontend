import grpc

from cache.shop import Shop
from core.emoji import Emoji
from core.screen import *
from core.text import bold, esc
from utils.catalog import Catalog

CURRENCY = "₽"


def _unavailable(back: View | None = None) -> View:
    return View(
        f"{Emoji.WARNING} Не удалось загрузить каталог. Попробуйте чуть позже.",
        kb([btn("Назад", "main")]),
    )


class CategoriesScreen(Screen):
    name = "categories"

    def __init__(self, catalog: Catalog, shop: Shop):
        self.catalog = catalog
        self.shop = shop

    async def render(self, ctx: Ctx) -> View:
        try:
            categories = await self.catalog.categories()
        except grpc.aio.AioRpcError:
            return _unavailable()

        try:
            photo = await self.shop.banner("categories")
        except grpc.aio.AioRpcError:
            photo = None

        if not categories:
            return View("Каталог пока пуст.", kb([btn("Назад", "main")]), photo=photo)

        rows = [[btn(c.name or c.id, "products", arg=c.id)] for c in categories]
        rows.append([btn(f"{Emoji.BACK} Назад", "main")])
        return View(bold("Выберите категорию"), kb(*rows), photo=photo)


class ProductsScreen(Screen):
    name = "products"

    def __init__(self, catalog: Catalog):
        self.catalog = catalog

    async def on_enter(self, ctx: Ctx) -> Goto | None:
        # запоминаем категорию, чтобы экран предметов мог вернуться сюда
        await ctx.state.update_data(category_id=ctx.arg)
        return None

    async def render(self, ctx: Ctx) -> View:
        try:
            products = await self.catalog.products(ctx.arg)
        except grpc.aio.AioRpcError as e:
            if e.code() == grpc.StatusCode.NOT_FOUND:      # устаревшая кнопка
                return View("Эта категория больше не доступна.",
                            kb([btn(f"{Emoji.BACK} Назад", "categories")]))
            return _unavailable()

        if not products:
            return View("В этой категории пока нет продуктов.",
                        kb([btn(f"{Emoji.BACK} Назад", "categories")]))

        rows = [[btn(p.title, "items", arg=p.id)] for p in products]
        rows.append([btn(f"{Emoji.BACK} Назад", "categories")])
        return View(bold("Выберите продукт"), kb(*rows))


class ItemsScreen(Screen):
    name = "items"
    reset = False        # не очищаем FSM, там лежит category_id для кнопки «Назад»

    def __init__(self, catalog: Catalog):
        self.catalog = catalog

    async def render(self, ctx: Ctx) -> View:
        data = await ctx.state.get_data()
        category_id = data.get("category_id")
        back = (btn(f"{Emoji.BACK} Назад", "products", arg=category_id)
                if category_id else btn(f"{Emoji.BACK} Назад", "categories"))

        try:
            resp = await self.catalog.items(ctx.arg)
        except grpc.aio.AioRpcError as e:
            if e.code() == grpc.StatusCode.NOT_FOUND:
                return View("Этот продукт больше не доступен.", kb([back]))
            return _unavailable()

        if not resp.items:
            return View("Для этого продукта пока нет вариантов.", kb([back]))

        rows = [[btn(item.title, "item", arg=item.id)] for item in resp.items]
        rows.append([back])

        return View(bold("Доступные варианты"), kb(*rows))

class ItemScreen(Screen):
    name = "item"
    reset = False

    def __init__(self, catalog: Catalog, shop: Shop):
        self.catalog = catalog
        self.shop = shop

    async def render(self, ctx: Ctx) -> View:
        try:
            resp = await self.catalog.item(ctx.arg)
        except grpc.aio.AioRpcError as e:
            if e.code() == grpc.StatusCode.NOT_FOUND:      # устаревшая кнопка
                return View("Этот вариант больше не доступен.",
                            kb([btn(f"{Emoji.BACK} Назад", "categories")]))
            return _unavailable()

        item = resp.item
        back = btn(f"{Emoji.BACK} Назад", "items", arg=item.product_id)

        text = [bold(esc(item.title))]
        if item.HasField("description"):
            text.append(esc(item.description))
        if resp.HasField("price"):
            text.append(f"{Emoji.MONEY} {'Цена: ' + bold(esc(resp.price) + ' ' + CURRENCY)}")
        if item.HasField("warning"):
            text.append(f"{Emoji.WARNING} {esc(item.warning)}")

        try:
            banners = (await self.shop.get()).config.banners
            photo = banners.get(item.id) or banners.get(item.product_id) or None
        except grpc.aio.AioRpcError:
            photo = None

        rows = [[btn(f"{Emoji.CARD} Оплатить", "payment", item.id)], [back]]

        return View("\n\n".join(text), kb(*rows), photo=photo)