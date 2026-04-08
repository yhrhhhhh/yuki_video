from functools import lru_cache
import json
from typing import Any

import httpx

from app.core.config import settings
from app.core.exceptions import BadRequestError, ExternalServiceError
from app.domain.enums import MediaType, TaskStatus
from app.integrations.media.prompt_builder import build_media_prompt
from app.integrations.media.volcengine_signer import VolcengineSigner
from app.schemas.media_task import CreateMediaTaskRequest, MediaGenerationSource


class JimengClient:
    def __init__(self) -> None:
        self._signer = VolcengineSigner(
            access_key=settings.jimeng_access_key,
            secret_key=settings.jimeng_secret_key,
            region=settings.jimeng_region,
            service=settings.jimeng_service,
        )

    def submit_generation(
        self,
        payload: CreateMediaTaskRequest,
        source: MediaGenerationSource,
    ) -> str:
        self._ensure_configured(media_type=payload.media_type)
        query_params = {
            "Action": self._resolve_submit_action(payload.media_type),
            "Version": settings.jimeng_action_version,
        }
        request_body = self._build_submit_body(payload, source)
        response = self._send_request(query_params=query_params, request_body=request_body)
        task_id = self._extract_task_id(response)
        if not task_id:
            raise BadRequestError("Jimeng submit response did not include task id.")
        return task_id

    def query_generation(self, external_task_id: str, media_type: MediaType) -> dict[str, Any]:
        self._ensure_configured(media_type=media_type)
        req_key = self._resolve_req_key(media_type)
        response = self._send_request(
            query_params={
                "Action": settings.jimeng_query_action,
                "Version": settings.jimeng_action_version,
            },
            request_body={
                "req_key": req_key,
                "task_id": external_task_id,
            },
        )
        task_status = self._map_status(response)
        return {
            "status": task_status,
            "result_url": self._extract_result_url(response),
            "error_message": self._extract_error_message(response, task_status),
        }

    def _build_submit_body(
        self,
        payload: CreateMediaTaskRequest,
        source: MediaGenerationSource,
    ) -> dict[str, Any]:
        body: dict[str, Any] = {
            "req_key": self._resolve_req_key(payload.media_type),
            "prompt": build_media_prompt(payload, source),
            "ratio": payload.aspect_ratio,
        }
        if payload.media_type == MediaType.video and payload.duration_seconds:
            body["duration"] = payload.duration_seconds
        if payload.style_hint:
            body["style"] = payload.style_hint
        return body

    def _send_request(self, query_params: dict[str, str], request_body: dict[str, Any]) -> dict[str, Any]:
        serialized_body = json.dumps(request_body, ensure_ascii=False, separators=(",", ":"))
        signed_request = self._signer.sign(
            method="POST",
            base_url=settings.jimeng_base_url,
            query_params=query_params,
            body=serialized_body,
        )
        with httpx.Client(timeout=settings.jimeng_timeout_seconds) as client:
            try:
                response = client.post(
                    signed_request.url,
                    headers=signed_request.headers,
                    content=serialized_body.encode("utf-8"),
                )
                response.raise_for_status()
                return response.json()
            except httpx.HTTPError as exc:
                raise ExternalServiceError(f"Jimeng request failed: {exc}") from exc

    def _resolve_submit_action(self, media_type: MediaType) -> str:
        if media_type == MediaType.video:
            return settings.jimeng_submit_action_video
        return settings.jimeng_submit_action_image

    def _resolve_req_key(self, media_type: MediaType) -> str:
        if media_type == MediaType.video:
            return settings.jimeng_video_req_key
        return settings.jimeng_image_req_key

    def _ensure_configured(self, media_type: MediaType) -> None:
        required_values = {
            "jimeng_access_key": settings.jimeng_access_key,
            "jimeng_secret_key": settings.jimeng_secret_key,
            "jimeng_action_version": settings.jimeng_action_version,
            "jimeng_query_action": settings.jimeng_query_action,
        }
        if media_type == MediaType.video:
            required_values["jimeng_submit_action_video"] = settings.jimeng_submit_action_video
            required_values["jimeng_video_req_key"] = settings.jimeng_video_req_key
        else:
            required_values["jimeng_submit_action_image"] = settings.jimeng_submit_action_image
            required_values["jimeng_image_req_key"] = settings.jimeng_image_req_key
        missing = [key for key, value in required_values.items() if not value]
        if missing:
            joined = ", ".join(missing)
            raise BadRequestError(f"Missing Jimeng configuration: {joined}.")

    @staticmethod
    def _extract_task_id(response: dict[str, Any]) -> str | None:
        candidates = [
            response.get("task_id"),
            _deep_get(response, ["data", "task_id"]),
            _deep_get(response, ["Result", "task_id"]),
        ]
        for candidate in candidates:
            if isinstance(candidate, str) and candidate:
                return candidate
        return None

    @staticmethod
    def _extract_result_url(response: dict[str, Any]) -> str | None:
        possible_values = [
            response.get("image_url"),
            response.get("video_url"),
            _deep_get(response, ["data", "image_url"]),
            _deep_get(response, ["data", "video_url"]),
            _deep_get(response, ["data", "result_url"]),
            _deep_get(response, ["Result", "image_url"]),
            _deep_get(response, ["Result", "video_url"]),
        ]
        for value in possible_values:
            if isinstance(value, str) and value:
                return value
        return None

    @staticmethod
    def _extract_error_message(response: dict[str, Any], task_status: TaskStatus) -> str | None:
        possible_values = [
            response.get("error_message"),
            _deep_get(response, ["error", "message"]),
            _deep_get(response, ["data", "error_message"]),
        ]
        for value in possible_values:
            if isinstance(value, str) and value:
                return value

        if task_status == TaskStatus.failed:
            message = response.get("message")
            if isinstance(message, str) and message and message.strip().lower() not in {"success", "ok"}:
                return message
        return None

    @staticmethod
    def _map_status(response: dict[str, Any]) -> TaskStatus:
        raw_status = (
            _deep_get(response, ["data", "status"])
            or _deep_get(response, ["Result", "status"])
            or response.get("status")
            or ""
        )
        if not isinstance(raw_status, str):
            return TaskStatus.running

        normalized = raw_status.lower()
        if normalized in {"done", "success", "succeeded", "finished"}:
            return TaskStatus.succeeded
        if normalized in {"failed", "error"}:
            return TaskStatus.failed
        if normalized in {"pending", "queued", "queueing"}:
            return TaskStatus.queued
        if normalized in {"canceled", "cancelled"}:
            return TaskStatus.canceled
        return TaskStatus.running


def _deep_get(payload: dict[str, Any], path: list[str]) -> Any:
    current: Any = payload
    for key in path:
        if not isinstance(current, dict):
            return None
        current = current.get(key)
    return current


@lru_cache
def get_jimeng_client() -> JimengClient:
    return JimengClient()
