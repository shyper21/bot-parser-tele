from telegram import Update
from telegram.ext import ContextTypes

from bot.services.access_guard import authorized


@authorized
async def start_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    context.user_data.clear()
    await update.effective_message.reply_text(
        "Telegram Parser QRIS — PREVIEW_ONLY\n\n"
        "Command tersedia:\n"
        "/raw_bonus YYYY-MM-DD\n"
        "/upload_bonus YYYY-MM-DD\n"
        "/list_batch\n"
        "/preview_batch BATCH_CODE\n"
        "/cancel_batch BATCH_CODE\n"
        "/approve_batch BATCH_CODE\n\n"
        "Bot ini tidak melakukan approve atau release worker."
    )


@authorized
async def approve_batch_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    await update.effective_message.reply_text(
        "Tahap PREVIEW_ONLY belum mendukung approve/release worker."
    )
