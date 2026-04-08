from enum import Enum


class MediaType(str, Enum):
    image = "image"
    video = "video"


class TaskStatus(str, Enum):
    pending = "pending"
    queued = "queued"
    running = "running"
    succeeded = "succeeded"
    failed = "failed"
    canceled = "canceled"
