<script setup lang="ts">
import { reactive, watch } from "vue";

import type { MediaType } from "../types/media";
import type { ScriptDocument } from "../types/script";

const props = defineProps<{
  document: ScriptDocument | null;
  isSubmitting: boolean;
  feedbackMessage?: string;
  feedbackIsError?: boolean;
}>();

const emit = defineEmits<{
  submit: [payload: { media_type: MediaType; aspect_ratio: string; duration_seconds?: number; style_hint?: string }];
}>();

const form = reactive<{
  media_type: MediaType;
  aspect_ratio: string;
  duration_seconds?: number;
  style_hint: string;
}>({
  media_type: "video" as MediaType,
  aspect_ratio: "16:9",
  duration_seconds: 5,
  style_hint: "",
});

watch(
  () => form.media_type,
  (mediaType) => {
    if (mediaType === "image") {
      form.duration_seconds = undefined;
      return;
    }

    form.duration_seconds = form.duration_seconds ?? 5;
  },
);

function submitTask(): void {
  if (!props.document || props.isSubmitting) {
    return;
  }

  emit("submit", { ...form });
}
</script>

<template>
  <section class="panel">
    <h2 class="panel-title">媒体生成</h2>
    <template v-if="document">
      <p v-if="feedbackMessage" class="feedback-text" :class="{ 'is-error': feedbackIsError }">
        {{ feedbackMessage }}
      </p>
      <div class="field">
        <label for="media-type">类型</label>
        <select id="media-type" v-model="form.media_type" :disabled="isSubmitting">
          <option value="video">视频</option>
          <option value="image">图片</option>
        </select>
      </div>
      <div class="field">
        <label for="aspect-ratio">比例</label>
        <select id="aspect-ratio" v-model="form.aspect_ratio" :disabled="isSubmitting">
          <option value="16:9">16:9</option>
          <option value="9:16">9:16</option>
          <option value="1:1">1:1</option>
        </select>
      </div>
      <div class="field">
        <label for="task-duration">时长（秒）</label>
        <input
          id="task-duration"
          v-model.number="form.duration_seconds"
          type="number"
          min="2"
          max="12"
          :disabled="form.media_type === 'image' || isSubmitting"
        />
      </div>
      <div class="field">
        <label for="style-hint">风格补充</label>
        <textarea id="style-hint" v-model="form.style_hint" rows="3" :disabled="isSubmitting" />
      </div>
      <button class="primary-button" :disabled="isSubmitting" @click="submitTask">
        {{ isSubmitting ? "提交中..." : "提交生成任务" }}
      </button>
    </template>
    <p v-else class="muted">保存脚本版本后，可以发起视频或图片生成。</p>
  </section>
</template>
