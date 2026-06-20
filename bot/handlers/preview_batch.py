from telegram import Update
from telegram.ext import ContextTypes

from bot.services.access_guard import authorized
from bot.services.formatter import format_batch_preview
from bot.services.parser_client import ParserClientError, ParserQrisClient


@authorized
async def preview_batch_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if len(context.args) != 1:
        await update.effective_message.reply_text("Format: /preview_batch BATCH_CODE")
        return
    client: ParserQrisClient = context.application.bot_data["parser_client"]
    try:
        response = await client.batch_detail(context.args[0].strip())
        await update.effective_message.reply_text(format_batch_preview(response, max_items=20))
    except ParserClientError as exc:
        await update.effective_message.reply_text(f"Preview batch gagal dimuat: {str(exc)[:300]}")
