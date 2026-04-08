export type MediaType = "image" | "video";

export type TaskStatus =
  | "pending"
  | "queued"
  | "running"
  | "succeeded"
  | "failed"
  | "canceled";

export interface CreateMediaTaskRequest {
  document_id: string;
  version_id: string;
  media_type: MediaType;
  aspect_ratio: string;
  duration_seconds?: number;
  style_hint?: string;
}

export interface MediaTask {
  id: string;
  document_id: string;
  version_id: string;
  media_type: MediaType;
  status: TaskStatus;
  provider: string;
  aspect_ratio: string;
  duration_seconds?: number | null;
  style_hint?: string | null;
  external_task_id?: string | null;
  result_url?: string | null;
  error_message?: string | null;
}
