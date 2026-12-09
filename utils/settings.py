import os
from dataclasses import dataclass


@dataclass(frozen=True)
class Settings:
    bot_token: str
    redis_url: str
    merchant_alias: str
    merchant_grpc_addr: str
    user_grpc_addr: str
    payment_grpc_addr: str
    tls_ca: str
    tls_cert: str
    tls_key: str

    @classmethod
    def from_env(cls) -> "Settings":
        e = os.environ
        return cls(
            bot_token=e["BOT_TOKEN"],
            redis_url=e["REDIS_URL"],
            merchant_alias=e["MERCHANT_ALIAS"],
            merchant_grpc_addr=e["MERCHANT_GRPC_ADDR"],
            user_grpc_addr=e["USER_GRPC_ADDR"],
            payment_grpc_addr=e["PAYMENT_GRPC_ADDR"],
            tls_ca=e.get("TLS_CA", "certs/ca.crt"),
            tls_cert=e.get("TLS_CERT", "certs/bot.crt"),
            tls_key=e.get("TLS_KEY", "certs/bot.key"),
        )