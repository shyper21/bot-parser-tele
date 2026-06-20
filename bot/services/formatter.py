from __future__ import annotations

from typing import Any


def _value(data: dict[str, Any], *keys: str, default: Any = "-") -> Any:
    for key in keys:
        value = data.get(key)
        if value is not None and value != "":
            return value
    return default


def _batch(response: dict[str, Any]) -> dict[str, Any]:
    value = response.get("batch")
    return value if isinstance(value, dict) else response


def format_ingest_result(response: dict[str, Any]) -> str:
    batch = _batch(response)
    summary = batch.get("summary") if isinstance(batch.get("summary"), dict) else {}
    total_rows = _value(batch, "total_parsed", "total_rows", default=summary.get("total_parsed", 0))
    ready = _value(batch, "ready_items", "ready_count", default=summary.get("ready_items", 0))
    skipped = _value(batch, "skipped_items", "skipped_count", default=summary.get("skipped_items", 0))
    manual = _value(batch, "manual_review_items", "manual_review_count", default=summary.get("manual_review_items", 0))
    duplicate_note = "\nCatatan: request duplikat, batch lama ditampilkan." if response.get("duplicate") else ""
    return (
        "Preview Parser QRIS berhasil dibuat.\n\n"
        f"Batch: {_value(batch, 'batch_code')}\n"
        f"Status: {_value(batch, 'preview_status')}\n"
        f"Total rows: {total_rows}\n"
        f"Ready: {ready}\n"
        f"Skipped: {skipped}\n"
        f"Manual review: {manual}"
        f"{duplicate_note}\n\n"
        "Hasil dapat dicek di dashboard Parser Depo dan Bonus Harian.\n"
        "Mode PREVIEW_ONLY: tidak ada approve atau release worker."
    )


def format_batch_list(response: dict[str, Any], limit: int = 10) -> str:
    batches = response.get("batches") if isinstance(response.get("batches"), list) else []
    if not batches:
        return "Belum ada batch Telegram Parser QRIS."
    lines = ["Batch Telegram Parser QRIS terbaru:"]
    for index, batch in enumerate(batches[:limit], start=1):
        lines.extend(
            [
                "",
                f"{index}. {_value(batch, 'batch_code')}",
                f"   Tanggal: {_value(batch, 'bonus_date')}",
                f"   Status: {_value(batch, 'preview_status')}",
                f"   Ready: {_value(batch, 'ready_items', 'ready_count', default=0)} | "
                f"Manual: {_value(batch, 'manual_review_items', 'manual_review_count', default=0)}",
            ]
        )
    return "\n".join(lines)


def format_batch_preview(response: dict[str, Any], max_items: int = 20) -> str:
    batch = _batch(response)
    items = response.get("preview_items") if isinstance(response.get("preview_items"), list) else []
    lines = [
        "Preview Batch Telegram Parser QRIS",
        "",
        f"Batch: {_value(batch, 'batch_code')}",
        f"Tanggal: {_value(batch, 'bonus_date')}",
        f"Status: {_value(batch, 'preview_status')}",
        f"Parsed: {_value(batch, 'total_parsed', default=0)}",
        f"Ready: {_value(batch, 'ready_items', default=0)}",
        f"Skipped: {_value(batch, 'skipped_items', default=0)}",
        f"Manual review: {_value(batch, 'manual_review_items', default=0)}",
    ]
    if not items:
        lines.extend(["", "Tidak ada item preview."])
    else:
        lines.extend(["", f"Item preview (maksimal {max_items}):"])
        for index, item in enumerate(items[:max_items], start=1):
            member = _value(item, "member_name", "member_id")
            lines.append(
                f"{index}. {_value(item, 'login_id')} | {member} | "
                f"Bonus {_value(item, 'amount_bo', default=0)} | {_value(item, 'status')}"
            )
        if len(items) > max_items:
            lines.append(f"... dan {len(items) - max_items} item lainnya di dashboard.")
    return "\n".join(lines)[:4000]


def format_cancel_result(response: dict[str, Any]) -> str:
    batch = _batch(response)
    return (
        "Preview batch berhasil dibatalkan.\n\n"
        f"Batch: {_value(batch, 'batch_code')}\n"
        f"Status: {_value(batch, 'preview_status')}\n"
        "Tidak ada task worker yang dibuat."
    )
