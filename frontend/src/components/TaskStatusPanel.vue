<script setup lang="ts">
import { computed } from "vue";

import type { MediaTask } from "../types/media";

const props = defineProps<{
  task: MediaTask | null;
}>();

const previewUrl = computed(() => props.task?.result_url ?? "");
const downloadUrl = computed(() =>
  props.task ? `/api/v1/media-tasks/${props.task.id}/download` : "",
);
const rawResultUrl = computed(() => props.task?.result_url ?? "");
</script>

<template>
  <section class="panel">
    <h2 class="panel-title">任务状态</h2>
    <template v-if="task">
      <span class="status-badge">{{ task.status }}</span>
      <p>任务 ID：{{ task.id }}</p>
      <p>供应商：{{ task.provider }}</p>
      <p>比例：{{ task.aspect_ratio }}</p>
      <p>外部任务 ID：{{ task.external_task_id ?? "待返回" }}</p>
      <div v-if="task.result_url" class="result-preview-block">
        <p class="muted" style="margin-bottom: 12px">生成结果</p>
        <div class="result-preview-shell">
          <video
            v-if="task.media_type === 'video'"
            class="result-preview-media"
            :src="previewUrl"
            controls
            playsinline
            preload="metadata"
          />
          <img v-else class="result-preview-media" :src="previewUrl" alt="生成结果预览" />
        </div>
        <div class="button-row" style="margin-top: 12px">
          <a class="secondary-button link-button" :href="rawResultUrl" target="_blank" rel="noreferrer">
            查看原始结果
          </a>
          <a class="primary-button link-button" :href="downloadUrl">
            下载到本地
          </a>
        </div>
      </div>
      <p v-else>生成结果：生成中</p>
      <p>错误信息：{{ task.error_message ?? "无" }}</p>
    </template>
    <p v-else class="muted">提交媒体任务后，状态会显示在这里。</p>
  </section>
</template>
