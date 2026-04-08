<script setup lang="ts">
import type { ScriptCandidate } from "../types/script";

import ScriptCandidateCard from "./ScriptCandidateCard.vue";

defineProps<{
  candidates: ScriptCandidate[];
  selectedCandidateId: string;
  canRefresh: boolean;
  isRefreshing: boolean;
  isSelecting: boolean;
  feedbackMessage?: string;
  feedbackIsError?: boolean;
}>();

const emit = defineEmits<{
  select: [candidateId: string];
  refresh: [];
}>();
</script>

<template>
  <section class="panel">
    <div style="display: flex; justify-content: space-between; align-items: center; gap: 12px">
      <h2 class="panel-title">脚本候选</h2>
      <button
        class="secondary-button"
        :disabled="!canRefresh || isRefreshing || isSelecting"
        @click="emit('refresh')"
      >
        {{ isRefreshing ? "生成中..." : "换一批" }}
      </button>
    </div>
    <p v-if="feedbackMessage" class="feedback-text" :class="{ 'is-error': feedbackIsError }">
      {{ feedbackMessage }}
    </p>
    <p v-if="!candidates.length" class="muted empty-state">生成完成后，候选脚本会显示在这里。</p>
    <div class="card-grid">
      <ScriptCandidateCard
        v-for="candidate in candidates"
        :key="candidate.id"
        :candidate="candidate"
        :selected="candidate.id === selectedCandidateId"
        :disabled="isRefreshing || isSelecting"
        @select="emit('select', $event)"
      />
    </div>
  </section>
</template>
