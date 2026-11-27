import asyncio
import logging
import os

from aiogram import Bot, Dispatcher
from aiogram.fsm.storage.redis import RedisStorage
from dotenv import load_dotenv

load_dotenv()

# from backend import Backend                      # noqa: E402
from core.screen import Navigator                # noqa: E402
from handlers import router                      # noqa: E402
# from screens.change_email import ChangeEmailScreen          # noqa: E402
from screens.menu import MainScreen, ProfileScreen, SettingsScreen  # noqa: E402
# from screens.register import (                   # noqa: E402
#     RegisterConfirm, RegisterDone, RegisterEmail,
#     RegisterName, RegisterPassword, RegisterSubmit,
# )


async def main():
    logging.basicConfig(level=logging.INFO)

    # 1. зависимости
    # backend = Backend()

    # 2. экраны получают зависимости через конструктор
    nav = Navigator()
    nav.register(
        MainScreen(), ProfileScreen(), SettingsScreen(),
        # ChangeEmailScreen(backend),
        # RegisterName(), RegisterEmail(), RegisterPassword(), RegisterConfirm(),
        # RegisterSubmit(backend), RegisterDone(),
    )

    # 3. бот; nav попадает в workflow_data и инжектится в хэндлеры по имени
    bot = Bot(token=os.environ["BOT_TOKEN"])
    storage = RedisStorage.from_url(os.environ["REDIS_URL"], state_ttl=900, data_ttl=900)
    dp = Dispatcher(storage=storage, nav=nav)
    dp.include_router(router)
    # dp.shutdown.register(backend.close)

    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())