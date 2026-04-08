export interface GenerateCandidatesRequest {
  company_id: string;
  idea: string;
  platform?: string;
  duration_seconds?: number;
  media_goal?: string;
}

export interface ScriptCandidate {
  id: string;
  title: string;
  hook: string;
  tone: string;
  target_audience: string;
  script_content: string;
  call_to_action: string;
  visual_suggestion: string;
}

export interface GenerateCandidatesResponse {
  request_id: string;
  batch_id: string;
  items: ScriptCandidate[];
}

export interface ScriptVersion {
  id: string;
  version_number: number;
  title: string;
  hook: string;
  script_content: string;
  call_to_action: string;
  visual_suggestion: string;
}

export interface ScriptDocument {
  id: string;
  company_id: string;
  candidate_id: string;
  current_version: ScriptVersion;
  versions: ScriptVersion[];
}

export interface UpdateScriptVersionRequest {
  title: string;
  hook: string;
  script_content: string;
  call_to_action: string;
  visual_suggestion: string;
}
