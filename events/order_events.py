"""Слушатель событий заказов из Kafka (топик payments.order-events).

На каждое событие (оплачен / отменён / истёк) отправляет пользователю сообщение.
Offset коммитится после отправки, повторы гасит дедупликация по event_id в Redis.
"""
import asyncio
import json
import logging

from aiogram import Bot
from aiogram.exceptions import TelegramAPIError, TelegramForbiddenError, TelegramRetryAfter
from aiokafka import AIOKafkaConsumer
from redis.asyncio import Redis

from cache.shop import Shop
from core.emoji import Emoji
from core.text import bold
from utils.settings import Settings

RESTART_DELAY = 5.0          # пауза перед переподключением, она же backoff при сбоях
DEDUPE_TTL = 24 * 3600

TEXTS = {
    "order.paid": f"{bold(f'{Emoji.CHECK} Оплата получена')}\n\nЗаказ №{{id}} оплачен. Спасибо!",
    "order.cancelled": f"{bold('Заказ отменён')}\n\nЗаказ №{{id}} отменён.",
    "order.expired": f"{bold(f'{Emoji.TIMER} Время на оплату истекло')}\n\n"
                     "Заказ №{id} не был оплачен вовремя. Оформите заказ заново.",
}


class OrderEventsListener:
    def __init__(self, settings: Settings, bot: Bot, shop: Shop, redis: Redis):
        self._s = settings
        self._bot = bot
        self._shop = shop
        self._redis = redis

    async def run(self) -> None:
        """Работает до отмены задачи; при любой ошибке переподключается и перечитывает
        необработанное (offset не закоммичен)."""
        while True:
            try:
                await self._consume()
            except Exception:
                logging.exception("order events: failed, restart in %.0fs", RESTART_DELAY)
            await asyncio.sleep(RESTART_DELAY)

    async def _consume(self) -> None:
        consumer = AIOKafkaConsumer(
            self._s.kafka_topic,
            bootstrap_servers=self._s.kafka_brokers,
            group_id=self._s.kafka_group_id,
            enable_auto_commit=False,
            auto_offset_reset="earliest",
        )
        await consumer.start()
        logging.info("order events: listening %s", self._s.kafka_topic)
        try:
            async for msg in consumer:
                await self._handle(msg)
                await consumer.commit()
        finally:
            await consumer.stop()

    async def _handle(self, msg) -> None:
        try:
            event = json.loads(msg.value)
            event_type, order_id = str(event["type"]), int(event["order_id"])
            merchant_id, telegram_id = int(event["merchant_id"]), int(event["telegram_id"])
        except (ValueError, KeyError, TypeError):
            logging.error("order events: bad message %s[%s]@%s", msg.topic, msg.partition, msg.offset)
            return

        template = TEXTS.get(event_type)
        if template is None:
            return                                   # неизвестный тип: пропускаем

        # Топик общий для всех мерчантов, этот бот обслуживает одного.
        if merchant_id != (await self._shop.get()).id:
            return

        event_id = next((v.decode() for k, v in msg.headers or () if k == "event_id"), None)
        key = f"order:evt:{event_id or f'{msg.partition}:{msg.offset}'}"
        if await self._redis.exists(key):
            return

        await self._send(telegram_id, template.format(id=order_id))
        await self._redis.set(key, "1", ex=DEDUPE_TTL)

    async def _send(self, user_id: int, text: str) -> None:
        while True:
            try:
                await self._bot.send_message(user_id, text)
                return
            except TelegramRetryAfter as e:
                await asyncio.sleep(e.retry_after + 1)
            except TelegramForbiddenError:
                logging.info("order events: user %s blocked the bot, skip", user_id)
                return
            except TelegramAPIError as e:
                # сетевые ошибки и 5xx не ловим: пойдут наверх, консьюмер перезапустится и повторит
                if type(e).__name__ in ("TelegramNetworkError", "TelegramServerError", "RestartingTelegram"):
                    raise
                logging.exception("order events: telegram rejected message to %s, skip", user_id)
                return