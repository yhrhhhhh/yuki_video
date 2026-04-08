import { httpClient } from "./http";
import type { CreateMediaTaskRequest, MediaTask } from "../types/media";

export async function createMediaTask(payload: CreateMediaTaskRequest): Promise<MediaTask> {
  const { data } = await httpClient.post<MediaTask>("/media-tasks", payload);
  return data;
}

export async function fetchMediaTask(taskId: string): Promise<MediaTask> {
  const { data } = await httpClient.get<MediaTask>(`/media-tasks/${taskId}`);
  return data;
}
