from __future__ import annotations

import os
from dataclasses import dataclass
from functools import lru_cache

from dotenv import load_dotenv


@dataclass(frozen=True)
class Settings:
    telegram_bot_token: str
    parser_qris_base_url: str
    parser_api_token: str
    allowed_telegram_ids: frozenset[int]
    bot_mode: str


def _parse_allowed_ids(raw_value: str) -> frozenset[int]:
    ids: set[int] = set()
    for value in raw_value.replace(";", ",").split(","):
        value = value.strip()
        if not value:
            continue
        try:
            ids.add(int(value))
        except ValueError as exc:
            raise RuntimeError("ALLOWED_TELEGRAM_IDS harus berisi angka dipisahkan koma.") from exc
    if not ids:
        raise RuntimeError("ALLOWED_TELEGRAM_IDS belum diisi.")
    return frozenset(ids)


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    load_dotenv()
    token = os.getenv("TELEGRAM_BOT_TOKEN", "").strip()
    base_url = os.getenv("PARSER_QRIS_BASE_URL", "").strip().rstrip("/")
    parser_token = os.getenv("TELEGRAM_PARSER_QRIS_API_TOKEN", "").strip()
    mode = os.getenv("BOT_MODE", "PREVIEW_ONLY").strip().upper()

    missing = [
        name
        for name, value in (
            ("TELEGRAM_BOT_TOKEN", token),
            ("PARSER_QRIS_BASE_URL", base_url),
            ("TELEGRAM_PARSER_QRIS_API_TOKEN", parser_token),
        )
        if not value
    ]
    if missing:
        raise RuntimeError(f"Environment wajib belum diisi: {', '.join(missing)}")
    if mode != "PREVIEW_ONLY":
        raise RuntimeError("BOT_MODE wajib PREVIEW_ONLY pada tahap ini.")

    return Settings(
        telegram_bot_token=token,
        parser_qris_base_url=base_url,
        parser_api_token=parser_token,
        allowed_telegram_ids=_parse_allowed_ids(os.getenv("ALLOWED_TELEGRAM_IDS", "")),
        bot_mode=mode,
    )
