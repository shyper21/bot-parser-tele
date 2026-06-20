from __future__ import annotations

import logging
from datetime import datetime
from pathlib import Path

from telegram import Update
from telegram.ext import ContextTypes

from bot.services.access_guard import authorized
from bot.services.formatter import format_ingest_result
from bot.services.parser_client import ParserClientError, ParserQrisClient

logger = logging.getLogger(__name__)
ALLOWED_EXTENSIONS = {".csv", ".tsv", ".xlsx", ".xls"}
UPLOAD_DIR = Path(__file__).resolve().parents[1] / "storage" / "uploads"


def _valid_date(value: str) -> bool:
    try:
        datetime.strptime(value, "%Y-%m-%d")
        return True
    except ValueError:
        return False


@authorized
async def upload_bonus_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if len(context.args) != 1 or not _valid_date(context.args[0]):
        await update.effective_message.reply_text("Format: /upload_bonus YYYY-MM-DD")
        return
    context.user_data.clear()
    context.user_data["awaiting_upload_bonus"] = context.args[0]
    await update.effective_message.reply_text(
        f"Silakan kirim file deposit untuk tanggal {context.args[0]}.\n"
        "Format: .csv, .tsv, .xlsx, atau .xls"
    )


@authorized
async def receive_upload_bonus(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    bonus_date = context.user_data.get("awaiting_upload_bonus")
    document = update.effective_message.document
    if not bonus_date or not document:
        return
    safe_name = Path(document.file_name or "deposit").name
    extension = Path(safe_name).suffix.lower()
    if extension not in ALLOWED_EXTENSIONS:
        await update.effective_message.reply_text("File ditolak. Gunakan .csv, .tsv, .xlsx, atau .xls.")
        return

    context.user_data.clear()
    UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
    user_id = update.effective_user.id
    message_id = update.effective_message.message_id
    local_path = UPLOAD_DIR / f"{user_id}-{message_id}-{safe_name}"
    idempotency_key = f"telegram-file-{user_id}-{message_id}-{bonus_date}"
    client: ParserQrisClient = context.application.bot_data["parser_client"]
    await update.effective_message.reply_text("Mengunduh dan memproses file sebagai preview...")
    try:
        telegram_file = await document.get_file()
        await telegram_file.download_to_drive(custom_path=local_path)
        response = await client.ingest_file(
            bonus_date=bonus_date,
            file_path=local_path,
            idempotency_key=idempotency_key,
        )
        await update.effective_message.reply_text(format_ingest_result(response))
    except ParserClientError as exc:
        await update.effective_message.reply_text(f"Upload gagal: {str(exc)[:300]}")
    except Exception:
        logger.exception("Gagal mengunduh atau mengirim file deposit")
        await update.effective_message.reply_text("Upload gagal karena file tidak dapat diproses.")
    finally:
        try:
            local_path.unlink(missing_ok=True)
        except OSError:
            logger.exception("File sementara gagal dihapus: %s", local_path.name)
