from aiogram import Router
from aiogram.filters import Command, StateFilter
from aiogram.fsm.context import FSMContext
from aiogram.types import CallbackQuery, Message

from core.screen import Ctx, Nav, Navigator

from dishka import FromDishka

router = Router()


@router.message(Command("start"))
async def start(message: Message, state: FSMContext, nav: FromDishka[Navigator]):
    sent = await message.answer("…")
    ctx = Ctx(message.bot, message.from_user.id, sent.chat.id, sent.message_id, state)
    await nav.go(ctx, "main")


@router.callback_query(Nav.filter())
async def on_nav(call: CallbackQuery, callback_data: Nav, state: FSMContext, nav: FromDishka[Navigator]):
    ctx = Ctx(call.bot, call.from_user.id, call.message.chat.id,
              call.message.message_id, state, callback_data.arg)
    if await nav.go(ctx, callback_data.to):
        await call.answer()
    else:
        await call.answer("Кнопка устарела", show_alert=True)


@router.message(~StateFilter(None))          # любое сообщение во время диалога
async def on_input(message: Message, state: FSMContext, nav: FromDishka[Navigator]):
    await nav.handle_input(message, state)