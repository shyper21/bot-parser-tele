from __future__ import annotations

import logging
from pathlib import Path
from typing import Any

import httpx

from bot.config import Settings

logger = logging.getLogger(__name__)


class ParserClientError(RuntimeError):
    pass


class ParserQrisClient:
    """Client untuk router tunggal Telegram Parser QRIS Tahap 2B."""

    def __init__(self, settings: Settings) -> None:
        self._client = httpx.AsyncClient(
            base_url=settings.parser_qris_base_url,
            headers={"Authorization": f"Bearer {settings.parser_api_token}"},
            timeout=httpx.Timeout(45.0, connect=15.0),
        )

    async def close(self) -> None:
        await self._client.aclose()

    async def _request(self, method: str, action: str, **kwargs: Any) -> dict[str, Any]:
        params = dict(kwargs.pop("params", {}) or {})
        params["action"] = action
        try:
            response = await self._client.request(method, "/api/telegram-parser-qris", params=params, **kwargs)
            payload = response.json() if response.content else {}
        except (httpx.HTTPError, ValueError) as exc:
            logger.exception("Parser QRIS API request gagal untuk action=%s", action)
            raise ParserClientError("Parser QRIS API tidak dapat dihubungi.") from exc
        if response.is_error or payload.get("success") is not True:
            message = str(payload.get("message") or payload.get("error") or f"HTTP {response.status_code}")
            logger.error("Parser QRIS API menolak action=%s status=%s message=%s", action, response.status_code, message)
            raise ParserClientError(message[:300])
        return payload

    async def ingest_raw(
        self,
        *,
        bonus_date: str,
        raw_text: str,
        idempotency_key: str,
    ) -> dict[str, Any]:
        return await self._request(
            "POST",
            "ingest",
            json={
                "bonus_date": bonus_date,
                "raw_text": raw_text,
                "idempotency_key": idempotency_key,
                "source": "telegram-parser-qris",
            },
        )

    async def ingest_file(
        self,
        *,
        bonus_date: str,
        file_path: Path,
        idempotency_key: str,
    ) -> dict[str, Any]:
        with file_path.open("rb") as stream:
            return await self._request(
                "POST",
                "ingest",
                data={
                    "bonus_date": bonus_date,
                    "idempotency_key": idempotency_key,
                    "source": "telegram-parser-qris",
                },
                files={"deposit_file": (file_path.name, stream, "application/octet-stream")},
            )

    async def list_batches(self, limit: int = 10) -> dict[str, Any]:
        return await self._request("GET", "batches", params={"limit": min(max(limit, 5), 10)})

    async def batch_detail(self, batch_code: str) -> dict[str, Any]:
        return await self._request("GET", "batch_detail", params={"batch_code": batch_code})

    async def cancel_batch(self, batch_code: str, telegram_user_id: int) -> dict[str, Any]:
        return await self._request(
            "POST",
            "cancel",
            json={"batch_code": batch_code, "cancelled_by": str(telegram_user_id)},
        )
