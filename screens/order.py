import logging
import re
import uuid
from datetime import datetime

import grpc
from aiogram.fsm.state import State, StatesGroup

from core.emoji import Emoji
from core.screen import *
from core.text import bold, esc
from merchant import merchant_pb2
from payment import payment_pb2
from screens.items import CURRENCY
from utils.backend import Backend
from utils.catalog import Catalog

MAX_VALUE_LEN = 512          # как MAX_ATTRIBUTE_LEN в payment-service
_EMAIL = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


class OrderStates(StatesGroup):
    attribute = State()       # ждём значение очередного атрибута


# ---------- вспомогательное ----------

def _catalog_notice(e: grpc.aio.AioRpcError) -> str:
    if e.code() == grpc.StatusCode.NOT_FOUND:
        return f"{Emoji.WARNING} Этот вариант больше не доступен."
    return f"{Emoji.WARNING} Не удалось загрузить каталог. Попробуйте чуть позже."


def _order_notice(e: grpc.aio.AioRpcError, op: str) -> str:
    """Понятный пользователю текст по коду ошибки payment-service (op: create | get | cancel)."""
    code = e.code()
    logging.warning("order %s: %s %s", op, code.name, e.details())

    match code:
        case grpc.StatusCode.NOT_FOUND:
            text = "Этот вариант больше не доступен." if op == "create" else "Заказ не найден."
        case grpc.StatusCode.INVALID_ARGUMENT:
            text = "Проверьте введённые данные и попробуйте снова."
        case grpc.StatusCode.ALREADY_EXISTS:
            text = "Заказ с такими данными уже создан, начните оформление заново."
        case grpc.StatusCode.FAILED_PRECONDITION:
            text = ("Этот заказ уже нельзя отменить." if op == "cancel"
                    else "Оплата этого варианта сейчас недоступна.")
        case _:
            text = "Оплата временно недоступна, попробуйте позже."
    return f"{Emoji.WARNING} {text}"


def _lost() -> Goto:
    return Goto("categories", notice=f"{Emoji.WARNING} Оформление заказа устарело, начните заново.")


def _missing(item: merchant_pb2.Item, values: dict[str, str]) -> merchant_pb2.ItemAttribute | None:
    """Первый атрибут товара, значение которого ещё не введено."""
    for a in item.attributes:
        if not (values.get(a.id) or "").strip():
            return a
    return None


def _validate(attr: merchant_pb2.ItemAttribute, text: str) -> str | None:
    """Текст ошибки для пользователя или None, если значение подходит."""
    value = text.strip()
    if not value:
        return "Значение не может быть пустым."
    if len(value) > MAX_VALUE_LEN:
        return f"Слишком длинное значение (максимум {MAX_VALUE_LEN} символов)."
    if attr.check == merchant_pb2.ITEM_ATTRIBUTE_CHECK_EMAIL and not _EMAIL.match(value):
        return "Введите корректный email, например name@example.com."
    return None


def _money(minor: int) -> str:
    return f"{minor // 100}.{minor % 100:02d}"


class _OrderScreen(Screen):
    """Общие зависимости экранов оформления: товар берём из каталога, заказы ведёт Backend."""

    def __init__(self, catalog: Catalog, backend: Backend, alias: str):
        self.catalog = catalog
        self.backend = backend
        self.alias = alias


# ---------- оформление ----------

class PaymentScreen(_OrderScreen):
    """Точка входа в оплату: если не все атрибуты заполнены, гонит по ним, иначе показывает заказ."""
    name = "payment"
    reset = False        # в FSM лежит контекст заказа

    async def on_enter(self, ctx: Ctx) -> Goto | None:
        if ctx.arg:      # вход из ItemScreen (или «Изменить данные»): новое оформление
            await ctx.state.update_data(
                order_item_id=ctx.arg, order_values={}, order_url=None, order_id=None,
                order_key=uuid.uuid4().hex)       # ключ идемпотентности этого оформления

        data = await ctx.state.get_data()
        item_id = data.get("order_item_id")
        if not item_id:
            return _lost()

        try:
            resp = await self.catalog.item(item_id)
        except grpc.aio.AioRpcError as e:
            return Goto("categories", notice=_catalog_notice(e))

        attr = _missing(resp.item, data.get("order_values") or {})
        if attr is None:
            return None

        await ctx.state.update_data(order_attr_id=attr.id)
        return Goto("attribute")

    async def render(self, ctx: Ctx) -> View:
        data = await ctx.state.get_data()
        item_id = data["order_item_id"]
        values = data.get("order_values") or {}

        try:
            resp = await self.catalog.item(item_id)
        except grpc.aio.AioRpcError as e:
            return View(_catalog_notice(e), kb([btn(f"{Emoji.BACK} Назад", "categories")]))

        item = resp.item
        text = [bold("Оформление заказа"), esc(item.title)]

        lines = [f"{esc(a.name)}: {esc(values[a.id])}" for a in item.attributes if a.id in values]
        if lines:
            text.append("\n".join(lines))
        if resp.HasField("price"):
            text.append(f"{Emoji.MONEY} {bold(esc(resp.price) + ' ' + CURRENCY)}")

        rows = [[btn(f"{Emoji.CARD} Оплатить", "pay")]]
        if item.attributes:
            rows.append([btn("Изменить данные", "payment", arg=item_id)])
        rows.append([btn(f"{Emoji.BACK} Отмена", "item", arg=item_id)])
        return View("\n\n".join(text), kb(*rows))


class AttributeScreen(_OrderScreen):
    """Спрашивает значение одного атрибута; после ввода возвращает на PaymentScreen."""
    name = "attribute"
    reset = False

    async def _load(self, ctx: Ctx):
        data = await ctx.state.get_data()
        item_id = data.get("order_item_id")
        if not item_id:
            return data, None, None
        resp = await self.catalog.item(item_id)
        attr = next((a for a in resp.item.attributes if a.id == data.get("order_attr_id")), None)
        return data, resp.item, attr

    async def render(self, ctx: Ctx) -> View:
        try:
            data, item, attr = await self._load(ctx)
        except grpc.aio.AioRpcError as e:
            return View(_catalog_notice(e), kb([btn(f"{Emoji.BACK} Назад", "categories")]))
        if item is None or attr is None:
            return View(f"{Emoji.WARNING} Оформление заказа устарело.",
                        kb([btn(f"{Emoji.BACK} В каталог", "categories")]))

        ids = [a.id for a in item.attributes]
        text = [bold(f"Шаг {ids.index(attr.id) + 1} из {len(ids)}"), bold(esc(attr.name))]
        if attr.text:
            text.append(esc(attr.text))
        text.append("Отправьте значение сообщением.")
        return View("\n\n".join(text),
                    kb([btn(f"{Emoji.BACK} Отмена", "item", arg=data["order_item_id"])]))

    async def on_input(self, ctx: Ctx, text: str) -> Goto | Retry | None:
        try:
            data, item, attr = await self._load(ctx)
        except grpc.aio.AioRpcError as e:
            return Goto("categories", notice=_catalog_notice(e))
        if item is None:
            return _lost()
        if attr is None:                 # конфиг изменился: пусть PaymentScreen разберётся
            return Goto("payment")

        error = _validate(attr, text)
        if error:
            return Retry(error)

        values = dict(data.get("order_values") or {})
        values[attr.id] = text.strip()
        await ctx.state.update_data(order_values=values)
        return Goto("payment")           # там проверят, остались ли незаполненные атрибуты


# State нельзя присваивать в теле класса, который не StatesGroup (__set_name__ падает),
# поэтому состояние ввода назначаем после создания класса
AttributeScreen.input_state = OrderStates.attribute


class PayScreen(_OrderScreen):
    """Создаёт заказ в payment-service и показывает ссылку на оплату."""
    name = "pay"
    reset = False

    async def on_enter(self, ctx: Ctx) -> Goto | None:
        data = await ctx.state.get_data()
        item_id = data.get("order_item_id")
        if not item_id:
            return _lost()
        if data.get("order_url"):        # повторное нажатие не создаёт второй заказ
            return None

        try:
            resp = await self.catalog.item(item_id)
        except grpc.aio.AioRpcError as e:
            return Goto("categories", notice=_catalog_notice(e))

        values = data.get("order_values") or {}
        if _missing(resp.item, values):
            return Goto("payment")

        # тот же ключ при повторе (двойной тап, ретрай после таймаута) вернёт тот же заказ
        key = data.get("order_key") or uuid.uuid4().hex
        await ctx.state.update_data(order_key=key)

        attributes = {a.id: values[a.id].strip() for a in resp.item.attributes}
        try:
            order = await self.backend.create_order(
                self.alias, ctx.user_id, resp.item.id, attributes, key)
        except grpc.aio.AioRpcError as e:
            return Goto("payment", notice=_order_notice(e, "create"))

        await ctx.state.update_data(order_id=order.id, order_url=order.pay_url or None)

        if order.status != payment_pb2.ORDER_STATUS_PENDING or not order.pay_url:
            return Goto("order")         # заказ по этому ключу уже оплачен, отменён или просрочен
        return None

    async def render(self, ctx: Ctx) -> View:
        data = await ctx.state.get_data()
        order_id = data["order_id"]
        text = [
            bold(f"Заказ №{esc(order_id)}"),
            "Нажмите кнопку, чтобы перейти к оплате. "
            "После оплаты вернитесь сюда и нажмите «Проверить оплату».",
        ]
        return View("\n\n".join(text), kb(
            [link_btn(f"{Emoji.CARD} Перейти к оплате", data["order_url"])],
            [btn(f"{Emoji.CHECK} Проверить оплату", "order", arg=str(order_id))],
            [btn(f"{Emoji.CROSS} Отменить заказ", "cancel_order", arg=str(order_id))],
            [btn("В меню", "main")],
        ))


# ---------- статус и отмена ----------

class OrderStatusScreen(_OrderScreen):
    """Текущее состояние заказа. Id берётся из кнопки, поэтому работает и после сброса FSM."""
    name = "order"
    reset = False

    async def render(self, ctx: Ctx) -> View:
        raw = ctx.arg or str((await ctx.state.get_data()).get("order_id") or "")
        catalog_back = kb([btn(f"{Emoji.BACK} В каталог", "categories")])
        if not raw.isdigit():
            return View(f"{Emoji.WARNING} Заказ не найден.", catalog_back)

        try:
            order = await self.backend.get_order(self.alias, ctx.user_id, int(raw))
        except grpc.aio.AioRpcError as e:
            if e.code() == grpc.StatusCode.NOT_FOUND:
                return View(f"{Emoji.WARNING} Заказ не найден.", catalog_back)
            logging.warning("order get: %s %s", e.code().name, e.details())
            return View(
                f"{Emoji.WARNING} Не удалось получить статус заказа. Попробуйте ещё раз.",
                kb([btn("Повторить", "order", arg=raw)], [btn("В меню", "main")]))

        return self._view(order)

    @staticmethod
    def _view(order: payment_pb2.Order) -> View:
        head = f"Заказ №{order.id}: {esc(order.item_title)}"
        arg = str(order.id)

        match order.status:
            case payment_pb2.ORDER_STATUS_PAID:
                return View(f"{bold(f'{Emoji.CHECK} Оплата получена')}\n\n{head}",
                            kb([btn("В меню", "main")]))

            case payment_pb2.ORDER_STATUS_PENDING:
                checked = datetime.now().strftime("%H:%M:%S")     # чтобы текст менялся при каждой проверке
                text = [
                    bold(f"{Emoji.TIMER} Ожидаем оплату"),
                    f"{head}\n{Emoji.MONEY} {bold(esc(_money(order.amount_minor)) + ' ' + CURRENCY)}",
                    "Если вы уже оплатили, подождите несколько секунд и нажмите "
                    f"«Проверить оплату». Проверено в {checked}.",
                ]
                rows = []
                if order.pay_url:
                    rows.append([link_btn(f"{Emoji.CARD} Перейти к оплате", order.pay_url)])
                rows += [
                    [btn(f"{Emoji.CHECK} Проверить оплату", "order", arg=arg)],
                    [btn(f"{Emoji.CROSS} Отменить заказ", "cancel_order", arg=arg)],
                    [btn("В меню", "main")],
                ]
                return View("\n\n".join(text), kb(*rows))

            case payment_pb2.ORDER_STATUS_CANCELLED:
                return View(f"{bold('Заказ отменён')}\n\n{head}",
                            kb([btn(f"{Emoji.BACK} В каталог", "categories")]))

            case payment_pb2.ORDER_STATUS_EXPIRED:
                return View(
                    f"{bold('Время на оплату истекло')}\n\n{head}\n\nОформите заказ заново.",
                    kb([btn(f"{Emoji.BACK} В каталог", "categories")]))

            case _:
                return View(f"{Emoji.WARNING} Неизвестный статус заказа.\n\n{head}",
                            kb([btn("В меню", "main")]))


class CancelScreen(_OrderScreen):
    """Отменяет заказ и уходит на другой экран; сам ничего не показывает."""
    name = "cancel_order"
    reset = False

    async def on_enter(self, ctx: Ctx) -> Goto | None:
        if not ctx.arg.isdigit():
            return _lost()

        try:
            await self.backend.cancel_order(self.alias, ctx.user_id, int(ctx.arg))
        except grpc.aio.AioRpcError as e:
            if e.code() == grpc.StatusCode.NOT_FOUND:
                return Goto("categories", notice=_order_notice(e, "cancel"))
            return Goto("order", notice=_order_notice(e, "cancel"))   # например, уже оплачен

        await ctx.state.update_data(order_id=None, order_url=None)
        return Goto("categories", notice=f"{Emoji.CHECK} Заказ отменён.")

    async def render(self, ctx: Ctx) -> View:      # недостижим: on_enter всегда делает редирект
        return View("Заказ отменён.", kb([btn("В меню", "main")]))