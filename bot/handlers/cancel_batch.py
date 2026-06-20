from telegram import Update
from telegram.ext import ContextTypes

from bot.services.access_guard import authorized
from bot.services.formatter import format_cancel_result
from bot.services.parser_client import ParserClientError, ParserQrisClient


@authorized
async def cancel_batch_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if len(context.args) != 1:
        await update.effective_message.reply_text("Format: /cancel_batch BATCH_CODE")
        return
    client: ParserQrisClient = context.application.bot_data["parser_client"]
    try:
        response = await client.cancel_batch(context.args[0].strip(), update.effective_user.id)
        await update.effective_message.reply_text(format_cancel_result(response))
    except ParserClientError as exc:
        await update.effective_message.reply_text(
            f"Batch tidak dibatalkan karena API menolak request: {str(exc)[:300]}"
        )
