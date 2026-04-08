from __future__ import annotations

from typing import Any

import httpx

from app.core.exceptions import BadRequestError, ExternalServiceError


class OpenAICompatibleClient:
    def __init__(
        self,
        *,
        base_url: str,
        api_key: str,
        timeout_seconds: float,
        default_headers: dict[str, str] | None = None,
    ) -> None:
        self._base_url = base_url.rstrip("/")
        self._api_key = api_key
        self._timeout_seconds = timeout_seconds
        self._default_headers = default_headers or {}

    def create_chat_completion(
        self,
        *,
        model: str,
        messages: list[dict[str, str]],
        extra_body: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        if not self._api_key:
            raise BadRequestError("Missing provider API key.")
        if not model:
            raise BadRequestError("Missing provider model configuration.")

        request_body: dict[str, Any] = {
            "model": model,
            "messages": messages,
            "temperature": 0.9,
        }
        if extra_body:
            request_body.update(extra_body)

        headers = {
            "Authorization": f"Bearer {self._api_key}",
            "Content-Type": "application/json",
            **self._default_headers,
        }
        with httpx.Client(timeout=self._timeout_seconds) as client:
            try:
                response = client.post(
                    f"{self._base_url}/chat/completions",
                    headers=headers,
                    json=request_body,
                )
                response.raise_for_status()
                return response.json()
            except httpx.HTTPError as exc:
                raise ExternalServiceError(f"LLM provider request failed: {exc}") from exc
