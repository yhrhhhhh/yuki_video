<script setup lang="ts">
import { computed, reactive } from "vue";

import type { GenerateCandidatesRequest } from "../types/script";

const props = defineProps<{
  isSubmitting: boolean;
  feedbackMessage?: string;
  feedbackIsError?: boolean;
}>();

const emit = defineEmits<{
  submit: [payload: GenerateCandidatesRequest];
}>();

const form = reactive<GenerateCandidatesRequest>({
  company_id: "",
  idea: "",
  platform: "",
  duration_seconds: 30,
  media_goal: "",
});

const isFormValid = computed(() => Boolean(form.company_id && form.idea.trim()));

function setCompanyId(companyId: string): void {
  form.company_id = companyId;
}

function submitForm(): void {
  if (props.isSubmitting || !isFormValid.value) {
    return;
  }

  emit("submit", { ...form });
}

defineExpose({
  setCompanyId,
});
</script>

<template>
  <section class="panel">
    <h2 class="panel-title">创意输入</h2>
    <p v-if="feedbackMessage" class="feedback-text" :class="{ 'is-error': feedbackIsError }">
      {{ feedbackMessage }}
    </p>
    <div class="field">
      <label for="idea">脚本想法</label>
      <textarea
        id="idea"
        v-model="form.idea"
        rows="6"
        placeholder="输入视频脚本的大致想法和描述"
        :disabled="isSubmitting"
      />
    </div>
    <div class="field">
      <label for="platform">投放平台</label>
      <input
        id="platform"
        v-model="form.platform"
        placeholder="如：抖音、小红书、视频号"
        :disabled="isSubmitting"
      />
    </div>
    <div class="field">
      <label for="duration">预估时长（秒）</label>
      <input
        id="duration"
        v-model.number="form.duration_seconds"
        type="number"
        min="5"
        :disabled="isSubmitting"
      />
    </div>
    <div class="field">
      <label for="goal">目标</label>
      <input
        id="goal"
        v-model="form.media_goal"
        placeholder="如：获客、品牌曝光、活动宣传"
        :disabled="isSubmitting"
      />
    </div>
    <button class="primary-button" :disabled="isSubmitting || !isFormValid" @click="submitForm">
      {{ isSubmitting ? "生成中..." : "生成 5 个脚本候选" }}
    </button>
  </section>
</template>
