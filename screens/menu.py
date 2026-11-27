from core.screen import *

class MainScreen(Screen):
    name = "main"

    async def render(self, ctx: Ctx) -> View:
        return View("Главное меню", kb(
            [btn("Профиль", "profile"), btn("Настройки", "settings")],
            [btn("Регистрация", "register_name", style=ButtonStyle.PRIMARY)],
        ))


class ProfileScreen(Screen):
    name = "profile"

    async def render(self, ctx: Ctx) -> View:
        return View("Ваш профиль", kb([btn("Назад", "main")]))


class SettingsScreen(Screen):
    name = "settings"

    async def render(self, ctx: Ctx) -> View:
        return View("Настройки", kb(
            [btn("Сменить почту", "change_email", style=ButtonStyle.DANGER)],
            [btn("Назад", "main")],
        ))