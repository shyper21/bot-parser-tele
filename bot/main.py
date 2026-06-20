from __future__ import annotations

import logging

from telegram import Update
from telegram.ext import Application, CommandHandler, ContextTypes, MessageHandler, filters

from bot.config import get_settings
from bot.handlers.cancel_batch import cancel_batch_command
from bot.handlers.list_batch import list_batch_command
from bot.handlers.preview_batch import preview_batch_command
from bot.handlers.raw_bonus import raw_bonus_command, receive_raw_bonus
from bot.handlers.start import approve_batch_command, start_command
from bot.handlers.upload_bonus import receive_upload_bonus, upload_bonus_command
from bot.services.parser_client import ParserQrisClient

logging.basicConfig(
    format="%(asctime)s %(levelname)s %(name)s: %(message)s",
    level=logging.INFO,
)
logger = logging.getLogger(__name__)


async def on_shutdown(application: Application) -> None:
    client: ParserQrisClient | None = application.bot_data.get("parser_client")
    if client:
        await client.close()


async def error_handler(update: object, context: ContextTypes.DEFAULT_TYPE) -> None:
    logger.exception("Telegram handler gagal", exc_info=context.error)
    if isinstance(update, Update) and update.effective_message:
        await update.effective_message.reply_text("Terjadi kesalahan internal. Silakan coba kembali nanti.")


def build_application() -> Application:
    settings = get_settings()
    application = (
        Application.builder()
        .token(settings.telegram_bot_token)
        .concurrent_updates(False)
        .post_shutdown(on_shutdown)
        .build()
    )
    application.bot_data["parser_client"] = ParserQrisClient(settings)
    application.add_handler(CommandHandler("start", start_command))
    application.add_handler(CommandHandler("raw_bonus", raw_bonus_command))
    application.add_handler(CommandHandler("upload_bonus", upload_bonus_command))
    application.add_handler(CommandHandler("list_batch", list_batch_command))
    application.add_handler(CommandHandler("preview_batch", preview_batch_command))
    application.add_handler(CommandHandler("cancel_batch", cancel_batch_command))
    application.add_handler(CommandHandler("approve_batch", approve_batch_command))
    application.add_handler(MessageHandler(filters.Document.ALL, receive_upload_bonus))
    application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, receive_raw_bonus))
    application.add_error_handler(error_handler)
    return application


def main() -> None:
    settings = get_settings()
    logger.info("Menjalankan Telegram Parser QRIS dalam mode %s", settings.bot_mode)
    build_application().run_polling(allowed_updates=Update.ALL_TYPES, drop_pending_updates=True)


if __name__ == "__main__":
    main()
