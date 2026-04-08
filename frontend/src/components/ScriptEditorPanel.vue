<script setup lang="ts">
import { reactive, watch } from "vue";

import type { ScriptDocument, UpdateScriptVersionRequest } from "../types/script";

const props = defineProps<{
  document: ScriptDocument | null;
  isSaving: boolean;
  feedbackMessage?: string;
  feedbackIsError?: boolean;
}>();

const emit = defineEmits<{
  save: [payload: UpdateScriptVersionRequest];
}>();

const form = reactive<UpdateScriptVersionRequest>({
  title: "",
  hook: "",
  script_content: "",
  call_to_action: "",
  visual_suggestion: "",
});

watch(
  () => props.document,
  (document) => {
    if (!document) {
      return;
    }

    form.title = document.current_version.title;
    form.hook = document.current_version.hook;
    form.script_content = document.current_version.script_content;
    form.call_to_action = document.current_version.call_to_action;
    form.visual_suggestion = document.current_version.visual_suggestion;
  },
  { immediate: true },
);

function saveVersion(): void {
  if (props.isSaving) {
    return;
  }

  emit("save", { ...form });
}
</script>

<template>
  <section class="panel">
    <h2 class="panel-title">脚本编辑</h2>
    <template v-if="document">
      <p v-if="feedbackMessage" class="feedback-text" :class="{ 'is-error': feedbackIsError }">
        {{ feedbackMessage }}
      </p>
      <div class="field">
        <label for="title">标题</label>
        <input id="title" v-model="form.title" :disabled="isSaving" />
      </div>
      <div class="field">
        <label for="hook">开场钩子</label>
        <input id="hook" v-model="form.hook" :disabled="isSaving" />
      </div>
      <div class="field">
        <label for="content">脚本正文</label>
        <textarea id="content" v-model="form.script_content" rows="10" :disabled="isSaving" />
      </div>
      <div class="field">
        <label for="cta">行动号召</label>
        <input id="cta" v-model="form.call_to_action" :disabled="isSaving" />
      </div>
      <div class="field">
        <label for="visual">画面建议</label>
        <textarea id="visual" v-model="form.visual_suggestion" rows="4" :disabled="isSaving" />
      </div>
      <p class="muted">当前版本：V{{ document.current_version.version_number }}</p>
      <button class="primary-button" :disabled="isSaving" @click="saveVersion">
        {{ isSaving ? "保存中..." : "保存为新版本" }}
      </button>
      <div v-if="document.versions.length" style="margin-top: 16px">
        <p class="muted" style="margin-bottom: 8px">版本历史</p>
        <div v-for="version in document.versions" :key="version.id" class="candidate-card" style="margin-bottom: 8px">
          <strong>V{{ version.version_number }}</strong>
          <p style="margin: 8px 0 0">{{ version.title }}</p>
        </div>
      </div>
    </template>
    <p v-else class="muted">选择脚本候选后，在这里编辑终稿。</p>
  </section>
</template>
