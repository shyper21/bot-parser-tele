from telegram import Update
from telegram.ext import ContextTypes

from bot.services.access_guard import authorized
from bot.services.formatter import format_batch_list
from bot.services.parser_client import ParserClientError, ParserQrisClient


@authorized
async def list_batch_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    client: ParserQrisClient = context.application.bot_data["parser_client"]
    try:
        response = await client.list_batches(limit=10)
        await update.effective_message.reply_text(format_batch_list(response, limit=10))
    except ParserClientError as exc:
        await update.effective_message.reply_text(f"Daftar batch gagal dimuat: {str(exc)[:300]}")
