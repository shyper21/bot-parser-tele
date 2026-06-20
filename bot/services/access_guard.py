from __future__ import annotations

from functools import wraps
from typing import Any, Awaitable, Callable

from telegram import Update
from telegram.ext import ContextTypes

from bot.config import get_settings

Handler = Callable[[Update, ContextTypes.DEFAULT_TYPE], Awaitable[Any]]


def is_authorized(update: Update) -> bool:
    user = update.effective_user
    return bool(user and user.id in get_settings().allowed_telegram_ids)


async def reject_access(update: Update) -> None:
    if update.effective_message:
        await update.effective_message.reply_text("Akses ditolak. Telegram user ID Anda tidak terdaftar.")


def authorized(handler: Handler) -> Handler:
    @wraps(handler)
    async def wrapped(update: Update, context: ContextTypes.DEFAULT_TYPE) -> Any:
        if not is_authorized(update):
            await reject_access(update)
            return None
        return await handler(update, context)

    return wrapped
