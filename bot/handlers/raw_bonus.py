from __future__ import annotations

from datetime import datetime

from telegram import Update
from telegram.ext import ContextTypes

from bot.services.access_guard import authorized
from bot.services.formatter import format_ingest_result
from bot.services.parser_client import ParserClientError, ParserQrisClient


def _valid_date(value: str) -> bool:
    try:
        datetime.strptime(value, "%Y-%m-%d")
        return True
    except ValueError:
        return False


@authorized
async def raw_bonus_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if len(context.args) != 1 or not _valid_date(context.args[0]):
        await update.effective_message.reply_text("Format: /raw_bonus YYYY-MM-DD")
        return
    context.user_data.clear()
    context.user_data["awaiting_raw_bonus"] = context.args[0]
    await update.effective_message.reply_text(
        f"Silakan kirim raw text deposit untuk tanggal {context.args[0]}.\n"
        "Pesan teks berikutnya akan diproses sebagai preview."
    )


@authorized
async def receive_raw_bonus(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    bonus_date = context.user_data.get("awaiting_raw_bonus")
    if not bonus_date or not update.effective_message.text:
        return
    raw_text = update.effective_message.text.strip()
    if not raw_text:
        await update.effective_message.reply_text("Raw text kosong. Jalankan /raw_bonus lagi.")
        context.user_data.clear()
        return
    context.user_data.clear()
    user_id = update.effective_user.id
    message_id = update.effective_message.message_id
    idempotency_key = f"telegram-raw-{user_id}-{message_id}-{bonus_date}"
    client: ParserQrisClient = context.application.bot_data["parser_client"]
    await update.effective_message.reply_text("Memproses raw deposit sebagai preview...")
    try:
        response = await client.ingest_raw(
            bonus_date=bonus_date,
            raw_text=raw_text,
            idempotency_key=idempotency_key,
        )
        await update.effective_message.reply_text(format_ingest_result(response))
    except ParserClientError as exc:
        await update.effective_message.reply_text(f"Ingest gagal: {str(exc)[:300]}")
