from mimetypes import guess_extension
from urllib.parse import urlparse

import httpx
from fastapi import APIRouter, Depends, status
from fastapi.responses import StreamingResponse
from starlette.background import BackgroundTask

from app.core.exceptions import ExternalServiceError, NotFoundError
from app.domain.enums import MediaType
from app.schemas.media_task import CreateMediaTaskRequest, MediaTaskResponse
from app.services.media_task_service import MediaTaskService, get_media_task_service

router = APIRouter()


@router.post(
    "",
    response_model=MediaTaskResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Create a media generation task",
)
def create_media_task(
    payload: CreateMediaTaskRequest,
    service: MediaTaskService = Depends(get_media_task_service),
) -> MediaTaskResponse:
    return service.create_task(payload)


@router.get(
    "/{task_id}",
    response_model=MediaTaskResponse,
    summary="Get media task status",
)
def get_media_task(
    task_id: str,
    service: MediaTaskService = Depends(get_media_task_service),
) -> MediaTaskResponse:
    return service.get_task(task_id)


@router.get(
    "/{task_id}/download",
    summary="Download generated media result",
)
async def download_media_task_result(
    task_id: str,
    service: MediaTaskService = Depends(get_media_task_service),
) -> StreamingResponse:
    task = service.get_task(task_id)
    if not task.result_url:
        raise NotFoundError("Media task result is not ready.")

    client = httpx.AsyncClient(timeout=120.0, follow_redirects=True)
    try:
        request = client.build_request("GET", task.result_url)
        upstream_response = await client.send(request, stream=True)
        upstream_response.raise_for_status()
    except httpx.HTTPError as exc:
        await client.aclose()
        raise ExternalServiceError(f"Failed to download media result: {exc}") from exc

    content_type = upstream_response.headers.get("content-type") or _default_content_type(task.media_type)
    filename = _build_download_filename(
        task_id=task.id,
        media_type=task.media_type,
        source_url=task.result_url,
        content_type=content_type,
    )
    headers = {"Content-Disposition": f'attachment; filename="{filename}"'}
    background = BackgroundTask(_close_upstream_resources, upstream_response, client)
    return StreamingResponse(
        upstream_response.aiter_bytes(),
        media_type=content_type,
        headers=headers,
        background=background,
    )


async def _close_upstream_resources(response: httpx.Response, client: httpx.AsyncClient) -> None:
    await response.aclose()
    await client.aclose()


def _default_content_type(media_type: MediaType) -> str:
    if media_type == MediaType.video:
        return "video/mp4"
    return "image/png"


def _build_download_filename(
    *,
    task_id: str,
    media_type: MediaType,
    source_url: str,
    content_type: str,
) -> str:
    parsed_path = urlparse(source_url).path
    suffix = ""
    if "." in parsed_path.rsplit("/", maxsplit=1)[-1]:
        suffix = "." + parsed_path.rsplit(".", maxsplit=1)[-1]
    if not suffix:
        suffix = guess_extension(content_type.split(";", maxsplit=1)[0].strip()) or ""
    if not suffix:
        suffix = ".mp4" if media_type == MediaType.video else ".png"
    return f"media-task-{task_id}{suffix}"
