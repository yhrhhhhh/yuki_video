<script setup lang="ts">
import { onMounted, onUnmounted, ref } from "vue";
import axios from "axios";

import { fetchCompanies } from "../api/companyApi";
import { createMediaTask, fetchMediaTask } from "../api/mediaApi";
import {
  createScriptDocument,
  createScriptVersion,
  fetchScriptDocument,
  generateCandidates,
  refreshCandidates,
} from "../api/scriptApi";
import CompanySelector from "../components/CompanySelector.vue";
import IdeaInputPanel from "../components/IdeaInputPanel.vue";
import MediaGenerationPanel from "../components/MediaGenerationPanel.vue";
import ScriptCandidateList from "../components/ScriptCandidateList.vue";
import ScriptEditorPanel from "../components/ScriptEditorPanel.vue";
import TaskStatusPanel from "../components/TaskStatusPanel.vue";
import type { CompanySummary } from "../types/company";
import type { MediaTask, MediaType } from "../types/media";
import type {
  GenerateCandidatesRequest,
  ScriptCandidate,
  ScriptDocument,
  UpdateScriptVersionRequest,
} from "../types/script";

const companies = ref<CompanySummary[]>([]);
const selectedCompanyId = ref("");
const requestId = ref("");
const latestGenerationPayload = ref<GenerateCandidatesRequest | null>(null);
const candidates = ref<ScriptCandidate[]>([]);
const selectedCandidateId = ref("");
const selectedDocument = ref<ScriptDocument | null>(null);
const currentTask = ref<MediaTask | null>(null);
const ideaPanelRef = ref<{ setCompanyId: (companyId: string) => void } | null>(null);
const companiesError = ref("");
const isGenerating = ref(false);
const generationMessage = ref("");
const generationError = ref("");
const isRefreshing = ref(false);
const isSelectingCandidate = ref(false);
const candidateMessage = ref("");
const candidateError = ref("");
const isSavingVersion = ref(false);
const documentMessage = ref("");
const documentError = ref("");
const isCreatingTask = ref(false);
const taskMessage = ref("");
const taskError = ref("");
let taskPollingTimer: number | null = null;

onMounted(async () => {
  try {
    companiesError.value = "";
    companies.value = await fetchCompanies();
    const firstCompany = companies.value[0];
    if (firstCompany) {
      selectedCompanyId.value = firstCompany.id;
      ideaPanelRef.value?.setCompanyId(firstCompany.id);
    }
  } catch (error) {
    companiesError.value = getErrorMessage(error, "公司列表加载失败，请刷新页面后重试。");
  }
});

onUnmounted(() => {
  if (taskPollingTimer) {
    window.clearTimeout(taskPollingTimer);
  }
});

function handleCompanyChange(companyId: string): void {
  selectedCompanyId.value = companyId;
  ideaPanelRef.value?.setCompanyId(companyId);
}

function getErrorMessage(error: unknown, fallback: string): string {
  if (axios.isAxiosError(error)) {
    const detail = error.response?.data?.detail;
    if (typeof detail === "string" && detail.trim()) {
      return detail;
    }

    if (Array.isArray(detail) && detail.length) {
      return detail
        .map((item) => {
          if (typeof item === "string") {
            return item;
          }

          if (item && typeof item === "object" && "msg" in item) {
            return String(item.msg);
          }

          return "";
        })
        .filter(Boolean)
        .join("；");
    }

    if (error.code === "ECONNABORTED") {
      return "请求超时，模型响应偏慢，请稍后重试。";
    }

    if (error.message) {
      return error.message;
    }
  }

  if (error instanceof Error && error.message) {
    return error.message;
  }

  return fallback;
}

async function handleGenerate(payload: GenerateCandidatesRequest): Promise<void> {
  latestGenerationPayload.value = payload;
  generationError.value = "";
  generationMessage.value = "正在生成 5 个脚本候选，通常需要 10 到 60 秒。";
  candidateMessage.value = "";
  candidateError.value = "";
  documentMessage.value = "";
  documentError.value = "";
  taskMessage.value = "";
  taskError.value = "";
  isGenerating.value = true;

  try {
    const response = await generateCandidates(payload);
    requestId.value = response.request_id;
    candidates.value = response.items;
    selectedCandidateId.value = "";
    selectedDocument.value = null;
    currentTask.value = null;
    generationMessage.value = `已生成 ${response.items.length} 个脚本候选，请选择一个继续编辑。`;
  } catch (error) {
    generationError.value = getErrorMessage(error, "脚本候选生成失败，请稍后重试。");
    generationMessage.value = "";
  } finally {
    isGenerating.value = false;
  }
}

async function handleRefresh(): Promise<void> {
  if (!requestId.value || !latestGenerationPayload.value) {
    return;
  }

  candidateError.value = "";
  candidateMessage.value = "正在重新生成候选，请稍候。";
  isRefreshing.value = true;

  try {
    const response = await refreshCandidates({
      ...latestGenerationPayload.value,
      request_id: requestId.value,
    });
    candidates.value = response.items;
    selectedCandidateId.value = "";
    selectedDocument.value = null;
    currentTask.value = null;
    candidateMessage.value = `已刷新为 ${response.items.length} 个新候选。`;
  } catch (error) {
    candidateError.value = getErrorMessage(error, "刷新候选失败，请稍后重试。");
    candidateMessage.value = "";
  } finally {
    isRefreshing.value = false;
  }
}

async function handleSelectCandidate(candidateId: string): Promise<void> {
  candidateError.value = "";
  candidateMessage.value = "正在创建脚本文档，请稍候。";
  isSelectingCandidate.value = true;

  try {
    selectedCandidateId.value = candidateId;
    const document = await createScriptDocument(candidateId);
    selectedDocument.value = await fetchScriptDocument(document.id);
    documentMessage.value = "脚本文档已创建，可以继续编辑终稿。";
    candidateMessage.value = "";
  } catch (error) {
    selectedCandidateId.value = "";
    candidateError.value = getErrorMessage(error, "载入脚本文档失败，请重试。");
    candidateMessage.value = "";
  } finally {
    isSelectingCandidate.value = false;
  }
}

async function handleSaveVersion(payload: UpdateScriptVersionRequest): Promise<void> {
  const document = selectedDocument.value;
  if (!document) {
    return;
  }

  documentError.value = "";
  documentMessage.value = "正在保存新版本。";
  isSavingVersion.value = true;

  try {
    selectedDocument.value = await createScriptVersion(document.id, payload);
    documentMessage.value = "新版本已保存。";
  } catch (error) {
    documentError.value = getErrorMessage(error, "保存脚本版本失败，请稍后重试。");
    documentMessage.value = "";
  } finally {
    isSavingVersion.value = false;
  }
}

async function handleCreateMediaTask(payload: {
  media_type: MediaType;
  aspect_ratio: string;
  duration_seconds?: number;
  style_hint?: string;
}): Promise<void> {
  const document = selectedDocument.value;
  if (!document) {
    return;
  }

  taskError.value = "";
  taskMessage.value = "正在提交媒体生成任务。";
  isCreatingTask.value = true;

  try {
    currentTask.value = await createMediaTask({
      document_id: document.id,
      version_id: document.current_version.id,
      media_type: payload.media_type,
      aspect_ratio: payload.aspect_ratio,
      duration_seconds: payload.duration_seconds,
      style_hint: payload.style_hint,
    });
    taskMessage.value = "媒体任务已提交，正在等待生成结果。";
    scheduleTaskPolling();
  } catch (error) {
    taskError.value = getErrorMessage(error, "媒体任务提交失败，请稍后重试。");
    taskMessage.value = "";
  } finally {
    isCreatingTask.value = false;
  }
}

function scheduleTaskPolling(): void {
  if (!currentTask.value) {
    return;
  }

  if (taskPollingTimer) {
    window.clearTimeout(taskPollingTimer);
  }

  if (["succeeded", "failed", "canceled"].includes(currentTask.value.status)) {
    if (currentTask.value.status === "succeeded") {
      taskMessage.value = "媒体任务已完成。";
      taskError.value = "";
    }

    if (currentTask.value.status === "failed") {
      taskError.value = currentTask.value.error_message ?? "媒体任务失败，请检查提示词后重试。";
      taskMessage.value = "";
    }

    return;
  }

  taskPollingTimer = window.setTimeout(async () => {
    if (!currentTask.value) {
      return;
    }

    try {
      currentTask.value = await fetchMediaTask(currentTask.value.id);
      scheduleTaskPolling();
    } catch (error) {
      taskError.value = getErrorMessage(error, "媒体任务状态刷新失败，系统会自动继续重试。");
      scheduleTaskPolling();
    }
  }, 5000);
}
</script>

<template>
  <main class="page-shell">
    <header style="margin-bottom: 20px">
      <h1 style="margin: 0 0 8px">AI 内容生产流水线</h1>
      <p class="muted" style="margin: 0">
        公司资料、脚本候选、版本编辑、媒体生成任务，统一在一个工作台完成。
      </p>
    </header>
    <p v-if="companiesError" class="feedback-text is-error">{{ companiesError }}</p>

    <div class="workspace-grid">
      <div>
        <CompanySelector
          :companies="companies"
          :selected-company-id="selectedCompanyId"
          @change="handleCompanyChange"
        />
      </div>

      <div style="display: grid; gap: 20px">
        <IdeaInputPanel
          ref="ideaPanelRef"
          :is-submitting="isGenerating"
          :feedback-message="generationError || generationMessage"
          :feedback-is-error="Boolean(generationError)"
          @submit="handleGenerate"
        />
        <ScriptCandidateList
          :candidates="candidates"
          :selected-candidate-id="selectedCandidateId"
          :can-refresh="Boolean(requestId)"
          :is-refreshing="isRefreshing"
          :is-selecting="isSelectingCandidate"
          :feedback-message="candidateError || candidateMessage"
          :feedback-is-error="Boolean(candidateError)"
          @refresh="handleRefresh"
          @select="handleSelectCandidate"
        />
      </div>

      <div style="display: grid; gap: 20px">
        <ScriptEditorPanel
          :document="selectedDocument"
          :is-saving="isSavingVersion"
          :feedback-message="documentError || documentMessage"
          :feedback-is-error="Boolean(documentError)"
          @save="handleSaveVersion"
        />
        <MediaGenerationPanel
          :document="selectedDocument"
          :is-submitting="isCreatingTask"
          :feedback-message="taskError || taskMessage"
          :feedback-is-error="Boolean(taskError)"
          @submit="handleCreateMediaTask"
        />
        <TaskStatusPanel :task="currentTask" />
      </div>
    </div>
  </main>
</template>
