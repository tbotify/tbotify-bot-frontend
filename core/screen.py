import logging
from abc import ABC, abstractmethod
from dataclasses import dataclass, replace
from typing import ClassVar

from aiogram import Bot
from aiogram.enums import ButtonStyle
from aiogram.exceptions import TelegramBadRequest
from aiogram.filters.callback_data import CallbackData
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State
from aiogram.types import InlineKeyboardMarkup, Message, InputMediaPhoto
from aiogram.utils.keyboard import InlineKeyboardBuilder


class Nav(CallbackData, prefix="nav"):
    to: str
    arg: str = ""


def btn(
    title: str,
    to: str,
    arg: str = "",
    style: ButtonStyle | str | None = None,
) -> tuple[str, Nav, ButtonStyle | str | None]:
    return title, Nav(to=to, arg=arg), style


def link_btn(
    title: str,
    url: str,
    style: ButtonStyle | str | None = None,
) -> tuple[str, str, ButtonStyle | str | None]:
    """Кнопка-ссылка (открывает url, а не переходит на экран)."""
    return title, url, style


def kb(*rows: list[tuple[str, Nav | str, ButtonStyle | str | None]]) -> InlineKeyboardMarkup:
    b = InlineKeyboardBuilder()
    for row in rows:
        for title, cb, style in row:
            if isinstance(cb, str):
                b.button(text=title, url=cb, style=style)
            else:
                b.button(text=title, callback_data=cb, style=style)
    b.adjust(*[len(r) for r in rows])
    return b.as_markup()


@dataclass(frozen=True)
class View:
    text: str
    markup: InlineKeyboardMarkup | None = None
    photo: str | None = None

    def with_notice(self, notice: str) -> "View":
        return replace(self, text=f"{notice}\n\n{self.text}")


@dataclass(frozen=True)
class Goto:
    to: str
    notice: str | None = None


@dataclass(frozen=True)
class Retry:
    error: str


@dataclass
class Ctx:
    """Всё, что нужно экрану: кто, где и какое сообщение редактировать."""
    bot: Bot
    user_id: int
    chat_id: int
    message_id: int
    state: FSMContext
    arg: str = ""

    async def show(self, view: View) -> None:
        if view.photo:
            try:
                await self.bot.edit_message_media(
                    InputMediaPhoto(media=view.photo, caption=view.text),
                    chat_id=self.chat_id, message_id=self.message_id,
                    reply_markup=view.markup,
                )
                return
            except TelegramBadRequest as e:
                if "message is not modified" in str(e):
                    return
                # битая ссылка, слишком длинная подпись и т.п.: показываем без картинки
                logging.warning("Фото %s не показано: %s", view.photo, e)

        try:
            await self.bot.edit_message_text(
                view.text, chat_id=self.chat_id, message_id=self.message_id,
                reply_markup=view.markup,
            )
        except TelegramBadRequest as e:
            err = str(e)
            if "message is not modified" in err:
                return
            if "there is no text in the message to edit" in err:
                await self._replace_with_text(view)
                return
            logging.error("Не удалось отправить текст: %r", view.text)
            raise

    async def _replace_with_text(self, view: View) -> None:
        """Фото нельзя превратить обратно в текст, поэтому удаляем и отправляем заново."""
        try:
            await self.bot.delete_message(self.chat_id, self.message_id)
        except TelegramBadRequest:
            pass
        sent = await self.bot.send_message(self.chat_id, view.text, reply_markup=view.markup)
        self.message_id = sent.message_id
        await self.state.update_data(menu_msg_id=sent.message_id)


class Screen(ABC):
    name: ClassVar[str]                         # имя в Nav(to=...)
    input_state: ClassVar[State | None] = None  # состояние, пока экран ждёт текст
    requires_state: ClassVar[State | None] = None  # из какого состояния сюда можно попасть
    reset: ClassVar[bool] = True                # очищать данные FSM при входе

    @abstractmethod
    async def render(self, ctx: Ctx) -> View: ...

    async def on_enter(self, ctx: Ctx) -> Goto | None:
        """Побочные действия при входе. Вернуть Goto = редирект на другой экран."""
        return None

    async def on_input(self, ctx: Ctx, text: str) -> Goto | Retry | None:
        """Текст пользователя, пока он на этом экране."""
        return None


class Navigator:
    def __init__(self) -> None:
        self._screens: dict[str, Screen] = {}
        self._by_state: dict[str, Screen] = {}

    def register(self, *screens: Screen) -> None:
        for s in screens:
            self._screens[s.name] = s
            if s.input_state is not None:
                self._by_state[s.input_state.state] = s

    async def go(self, ctx: Ctx, name: str, notice: str | None = None) -> bool:
        screen = self._screens.get(name)
        if screen is None:
            return False

        # защита от устаревших кнопок и двойных нажатий
        if screen.requires_state is not None:
            if await ctx.state.get_state() != screen.requires_state.state:
                return False

        if screen.reset:
            await ctx.state.clear()
        await ctx.state.update_data(menu_msg_id=ctx.message_id)
        await ctx.state.set_state(screen.input_state)   # None = выйти из диалога

        redirect = await screen.on_enter(ctx)
        if redirect:
            return await self.go(ctx, redirect.to, redirect.notice)

        view = await screen.render(ctx)
        await ctx.show(view.with_notice(notice) if notice else view)
        return True

    async def handle_input(self, message: Message, state: FSMContext) -> None:
        # сообщение пользователя убираем всегда (там может быть пароль)
        try:
            await message.delete()
        except TelegramBadRequest:
            pass

        screen = self._by_state.get(await state.get_state() or "")
        data = await state.get_data()
        menu_id = data.get("menu_msg_id")
        if screen is None or not message.text or menu_id is None:
            return

        ctx = Ctx(message.bot, message.from_user.id, message.chat.id, menu_id, state)
        result = await screen.on_input(ctx, message.text)

        if isinstance(result, Goto):
            await self.go(ctx, result.to, result.notice)
        elif isinstance(result, Retry):
            view = await screen.render(ctx)
            await ctx.show(view.with_notice(f"⚠️ {result.error}"))