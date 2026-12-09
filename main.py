import asyncio
import logging
import os

from aiogram import Bot, Dispatcher
from aiogram.fsm.storage.redis import RedisStorage
from dishka import make_async_container
from dishka.integrations.aiogram import AiogramProvider, setup_dishka
from dotenv import load_dotenv

from utils.di import AppProvider

load_dotenv()

from core.screen import Navigator                # noqa: E402
from handlers import router                      # noqa: E402

async def main():
    logging.basicConfig(level=logging.INFO)

    container = make_async_container(AppProvider(), AiogramProvider())

    bot = await container.get(Bot)
    storage = await container.get(RedisStorage)
    nav = await container.get(Navigator)

    dp = Dispatcher(storage=storage, nav=nav)
    dp.include_router(router)
    setup_dishka(container=container, router=dp, auto_inject=True)

    try:
        await dp.start_polling(bot)
    except:
        await container.close()


if __name__ == "__main__":
    asyncio.run(main())