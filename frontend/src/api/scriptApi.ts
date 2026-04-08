import { httpClient } from "./http";
import type {
  GenerateCandidatesRequest,
  GenerateCandidatesResponse,
  ScriptDocument,
  UpdateScriptVersionRequest,
} from "../types/script";

export async function generateCandidates(
  payload: GenerateCandidatesRequest,
): Promise<GenerateCandidatesResponse> {
  const { data } = await httpClient.post<GenerateCandidatesResponse>(
    "/script-generation/batches",
    payload,
  );
  return data;
}

export async function refreshCandidates(
  payload: GenerateCandidatesRequest & { request_id: string },
): Promise<GenerateCandidatesResponse> {
  const { data } = await httpClient.post<GenerateCandidatesResponse>(
    "/script-generation/batches/refresh",
    payload,
  );
  return data;
}

export async function createScriptDocument(candidateId: string): Promise<ScriptDocument> {
  const { data } = await httpClient.post<ScriptDocument>("/script-documents", {
    candidate_id: candidateId,
  });
  return data;
}

export async function fetchScriptDocument(documentId: string): Promise<ScriptDocument> {
  const { data } = await httpClient.get<ScriptDocument>(`/script-documents/${documentId}`);
  return data;
}

export async function createScriptVersion(
  documentId: string,
  payload: UpdateScriptVersionRequest,
): Promise<ScriptDocument> {
  const { data } = await httpClient.post<ScriptDocument>(
    `/script-documents/${documentId}/versions`,
    payload,
  );
  return data;
}
